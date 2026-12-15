"""Audit the actual printed counterbore bridges and clear screw/lens openings.

Checks sampled G-code arcs as well as linear moves against both CAD and the
previous layer's actual deposited paths. This is not a physical fit test.
"""
from pathlib import Path
import sys,json,zipfile,re,math,xml.etree.ElementTree as E
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import numpy as np
import trimesh
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
N={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'

def transform(p,s):
    a=list(map(float,s.split()))
    return [sum(p[j]*a[j*3+i] for j in range(3))+a[9+i] for i in range(3)]

def main(folder):
    path=next(p for p in folder.glob('*.3mf') if 'bridge-regions' not in p.name)
    with zipfile.ZipFile(path) as z:
        code=z.read('Metadata/plate_1.gcode').decode();root=E.fromstring(z.read('3D/3dmodel.model'))
        build=root.find('m:build/m:item',N);obj=root.find("m:resources/m:object[@id='%s']"%build.get('objectid'),N)
        cfg=E.fromstring(z.read('Metadata/model_settings.config'));parts=cfg.find('object')
        types={p.get('id'):p.get('subtype') for p in parts.findall('part')};expected=trimesh.load_mesh(ROOT/'cad/v25/stl/07-camera-block.stl')
        blockers=[];normal=None
        for component in obj.findall('m:components/m:component',N):
            oid=component.get('objectid');sub=E.fromstring(z.read(component.get(P+'path').lstrip('/')))
            mesh=sub.find("m:resources/m:object[@id='%s']/m:mesh"%oid,N)
            vs=np.array([transform([float(v.get(a)) for a in 'xyz'],component.get('transform')) for v in mesh.findall('m:vertices/m:vertex',N)])
            fs=np.array([[int(t.get(a)) for a in ('v1','v2','v3')] for t in mesh.findall('m:triangles/m:triangle',N)])
            if types[oid]=='normal_part':
                normal=trimesh.Trimesh(vs,fs,process=False)
                assert len(fs)==len(expected.faces)
                from scipy.spatial import cKDTree
                assert cKDTree(expected.vertices).query(vs)[0].max()<.001
            else:
                assert types[oid]=='support_blocker';blockers.append([vs.min(axis=0).tolist(),vs.max(axis=0).tolist()])
        assert normal is not None and len(blockers)==3
        for bounds,(x,y) in zip(blockers,[(10.8,34.8),(36.8,60.8),(62.8,34.8)]):
            assert np.max(np.abs(np.array(bounds)-[[x-4.5,y-4.5,21.5],[x+4.5,y+4.5,22.3]]))<.001
        normal.vertices=np.array([transform(v,build.get('transform')) for v in normal.vertices])
        centers=[transform([x,y,0],build.get('transform'))[:2] for x,y in [(10.8,34.8),(36.8,60.8),(62.8,34.8)]]
        lens=transform([36.8,34.8,0],build.get('transform'))[:2]
    layers={};pos=[0.,0.,0.];feature='';h=None;w=.42;active=None
    for line in code.splitlines():
        if line.startswith('; Z_HEIGHT:'):h=round(float(line.split(':')[1]),4);active=None
        elif line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();active=None
        elif line.startswith('; LINE_WIDTH:'):w=float(line.split(':')[1]);active=None
        elif re.match(r'^G[0123] ',line):
            vals={k:float(v) for k,v in re.findall(r'([XYZEIJ])([-+\d.]+)',line.split(';')[0])}
            dest=[vals.get(k,pos[i]) for i,k in enumerate('XYZ')]
            if h is not None and vals.get('E',0)>0 and feature not in ('Custom','Flush','Undefined','Brim') and math.dist(pos[:2],dest[:2])>.0001:
                pts=[pos[:2]]
                if line.startswith(('G2 ','G3 ')) and ('I' in vals or 'J' in vals):
                    cx=pos[0]+vals.get('I',0);cy=pos[1]+vals.get('J',0);r=math.hypot(pos[0]-cx,pos[1]-cy)
                    a=math.atan2(pos[1]-cy,pos[0]-cx);b=math.atan2(dest[1]-cy,dest[0]-cx)
                    sweep=(b-a)%(2*math.pi) if line.startswith('G3 ') else -((a-b)%(2*math.pi));n=max(2,math.ceil(abs(sweep)*r/.05))
                    pts.extend([[cx+r*math.cos(a+sweep*i/n),cy+r*math.sin(a+sweep*i/n)] for i in range(1,n)])
                pts.append(dest[:2])
                if active is None:active={'feature':feature,'width':w,'points':pts};layers.setdefault(h,[]).append(active)
                else:active['points'].extend(pts[1:])
            else:active=None
            pos=dest
    assert not any('Support' in p['feature'] for paths in layers.values() for p in paths)
    rows=[];holes=[];fig,axes=plt.subplots(2,3,figsize=(12,8))
    for i,(x,y) in enumerate(centers):
        for row,height in enumerate((22.,22.2)):
            prev=layers[round(height-.2,4)];current=layers[height];region=Point(x,y).buffer(5.1)
            occupied=unary_union([LineString(p['points']).buffer(p['width']/2,cap_style=2) for p in prev]).intersection(region)
            # A line center within 0.20 mm of the last bead still has overlap
            # with a 0.42 mm bead; this accounts for normal perimeter offsets.
            supported=occupied.buffer(.20)
            ax=axes[row,i];ax.set_aspect('equal');ax.set_xlim(x-5.2,x+5.2);ax.set_ylim(y-5.2,y+5.2)
            for geom in getattr(occupied,'geoms',[occupied]):
                if geom.geom_type=='Polygon':
                    xs,ys=geom.exterior.xy;ax.fill(xs,ys,color='#bdd4ce',alpha=.7)
                    for ring in geom.interiors:ax.fill(*ring.xy,color='white')
            for p in current:
                line=LineString(p['points']);local=line.intersection(region)
                if local.is_empty:continue
                color='#ab4c98' if p['feature']=='Bridge' else '#263b43'
                for g in getattr(local,'geoms',[local]):
                    if g.geom_type!='LineString':continue
                    ax.plot(*g.xy,color=color,linewidth=1)
                    unsupported=g.difference(supported)
                    for gap in getattr(unsupported,'geoms',[unsupported]):
                        if gap.geom_type!='LineString' or gap.length<.25:continue
                        a,b=Point(gap.coords[0]),Point(gap.coords[-1])
                        rows.append(dict(well=i+1,layer_z_mm=height,feature=p['feature'],gap_length_mm=round(gap.length,4),endpoint_span_mm=round(a.distance(b),4),both_ends_anchored=a.distance(supported)<.001 and b.distance(supported)<.001))
            circle=plt.Circle((x,y),1.8,fill=False,color='#d07527',linestyle='--');ax.add_patch(circle)
            ax.set_title(f'Well {i+1} · layer {height:.1f} mm');ax.tick_params(labelsize=7)
        # Inspect deposited-path footprints through the shaft (0.05 mm guard
        # allows normal tessellation/line overlap; no cap or sacrificial layer).
        core=Point(x,y).buffer(1.75)
        intrusion=[];clear_diameters=[];closest=[]
        for h,paths in layers.items():
            if 22<=h<=25:
                footprint=unary_union([LineString(p['points']).buffer(p['width']/2,cap_style=2) for p in paths])
                clear_diameters.append(2*Point(x,y).distance(footprint))
                for ip,p in enumerate(paths):
                    geom=LineString(p['points']).buffer(p['width']/2,cap_style=2)
                    if Point(x,y).distance(geom)<1.78:closest.append(dict(z=h,feature=p['feature'],width=p['width'],diameter=round(2*Point(x,y).distance(geom),5)))
                area=footprint.intersection(core).area
                if area>1e-5:intrusion.append(dict(layer_z_mm=h,area_mm2=area))
        holes.append(dict(well=i+1,checked_clear_diameter_mm=3.5,nominal_hole_diameter_mm=3.6,minimum_toolpath_clear_diameter_mm=round(min(clear_diameters),4),closest_paths=closest,intrusion=intrusion))
    fig.suptitle('Actual screw-seat bridge paths — v25\nGreen: previous layer · purple: bridge · orange: 3.6 mm hole',fontsize=14)
    fig.tight_layout(rect=(0,0,1,.93));fig.savefig(folder/'counterbore-bridge-review.png',dpi=150);plt.close(fig)
    result=dict(project=path.name,source_mesh_matches=True,nonprinting_blockers=blockers,support_extrusion_cm3=0,
        screw_holes=holes,unsupported_runs=rows,max_gap_mm=max((r['gap_length_mm'] for r in rows),default=0),
        method='Sampled actual extrusion paths against the prior layer deposited bead footprint plus 0.20 mm overlap allowance. No support credit. Screw clearance checked on deposited bead footprints. Physical print untested.')
    (folder/'counterbore-bridge-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main(ROOT/(sys.argv[1] if len(sys.argv)>1 else 'output/v25/audit/v25-07-blocked-partial'))
