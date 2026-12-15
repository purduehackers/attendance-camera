"""Measure model extrusion outside the previous mesh section, without support credit.

This is a conservative geometric/toolpath audit, not a printed-hole fit test.
"""
from pathlib import Path
import json,zipfile,re,math,sys
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import trimesh
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[2]

def main(tag):
    folder=ROOT/'output/v24/audit'/tag;meta=json.loads((folder/'audit.json').read_text())
    mesh=trimesh.load_mesh(ROOT/meta['source_mesh']);lo=mesh.bounds[0]
    plate=json.loads((folder/'result.json').read_text())['sliced_plates'][0]
    offsets=[(o['bbox']['x']-lo[0],o['bbox']['y']-lo[1]) for o in plate['objects']]
    with zipfile.ZipFile(folder/'audit.3mf') as z:code=z.read('Metadata/plate_1.gcode').decode()
    from shapely.affinity import translate
    pos=[0.,0.,0.];feature='';height=None;relative=True;last_e=0;paths={};active=None
    wanted={'Bridge','Overhang wall','Outer wall','Inner wall','Bottom surface','Gap infill'}
    for line in code.splitlines():
        if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();active=None
        elif line.startswith('; Z_HEIGHT:'):height=round(float(line.split(':')[1]),4);active=None
        elif line.startswith('M83'):relative=True
        elif line.startswith('M82'):relative=False
        elif line.startswith('G92 '):
            m=re.search(r' E([-+\d.]+)',line)
            if m:last_e=float(m[1])
        elif re.match(r'^G[0123] ',line):
            vals={k:float(v) for k,v in re.findall(r'([XYZEIJ])([-+\d.]+)',line.split(';')[0])}
            dest=[vals.get(k,pos[i]) for i,k in enumerate('XYZ')]
            e=vals.get('E',0) if relative else vals.get('E',last_e)-last_e
            if 'E' in vals:last_e=vals['E']
            if height is not None and height>.4 and feature in wanted and e>0 and math.dist(pos[:2],dest[:2])>.0001:
                points=[pos[:2]]
                if line.startswith(('G2 ','G3 ')) and ('I' in vals or 'J' in vals):
                    cx=pos[0]+vals.get('I',0);cy=pos[1]+vals.get('J',0);r=math.hypot(pos[0]-cx,pos[1]-cy)
                    a=math.atan2(pos[1]-cy,pos[0]-cx);b=math.atan2(dest[1]-cy,dest[0]-cx)
                    sweep=(b-a)%(2*math.pi) if line.startswith('G3 ') else -((a-b)%(2*math.pi))
                    steps=max(2,math.ceil(abs(sweep)*r/.1))
                    points += [[cx+r*math.cos(a+sweep*i/steps),cy+r*math.sin(a+sweep*i/steps)] for i in range(1,steps)]
                points.append(dest[:2])
                if active is None:
                    active={'feature':feature,'points':points};paths.setdefault(height,[]).append(active)
                else:active['points'].extend(points[1:])
            else:active=None
            pos=dest
    gaps=[];checked=0
    for h,layer_paths in paths.items():
        section=mesh.section(plane_origin=[0,0,h-.3],plane_normal=[0,0,1])
        if section is None:continue
        shape=Polygon()
        for pts in section.discrete:
            if len(pts)>3:shape=shape.symmetric_difference(Polygon(pts[:,:2]).buffer(0))
        support=unary_union([translate(shape,xoff=x,yoff=y) for x,y in offsets]).buffer(.05)
        for p in layer_paths:
            line=LineString(p['points']);unsupported=line.difference(support);checked+=1
            for g in getattr(unsupported,'geoms',[unsupported]):
                if g.length<.3:continue
                a,b=g.coords[0],g.coords[-1]
                gaps.append(dict(feature=p['feature'],layer_z_mm=h,unsupported_path_mm=round(g.length,3),endpoint_span_mm=round(math.dist(a,b),3),both_ends_on_supported_region=Point(a).distance(support)<.001 and Point(b).distance(support)<.001,start_xy_mm=list(a),end_xy_mm=list(b)))
    result=dict(source=meta,method='G-code extrusion paths, including sampled arcs, minus mesh section 0.3 mm below layer top with 0.05 mm numerical buffer. Internal infill treated as supported. No support-toolpath credit. Not a physical fit test.',checked_layers=len(paths),checked_paths=checked,max_unsupported_path_mm=max((x['unsupported_path_mm'] for x in gaps),default=0),max_endpoint_span_mm=max((x['endpoint_span_mm'] for x in gaps),default=0),longest_gaps=sorted(gaps,key=lambda x:-x['unsupported_path_mm'])[:30],unanchored_runs_over_1mm=[x for x in gaps if not x['both_ends_on_supported_region'] and x['unsupported_path_mm']>1])
    (folder/'unsupported-path-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('source','longest_gaps','unanchored_runs_over_1mm')},indent=2));print('Unanchored runs over 1 mm:',len(result['unanchored_runs_over_1mm']),flush=True)
if __name__=='__main__':
    for tag in sys.argv[1:]:main(tag)
