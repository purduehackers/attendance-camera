"""Check bridge spans against placed mesh sections for both A1 and H2D."""
from pathlib import Path
import json,zipfile,re,sys,xml.etree.ElementTree as E,math
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import numpy as np,trimesh
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[2]
NS={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def transform(v,raw):
    a=list(map(float,raw.split())) if raw else [1,0,0,0,1,0,0,0,1,0,0,0]
    return [sum(v[j]*a[j*3+i] for j in range(3))+a[9+i] for i in range(3)]
def main(key):
    folder=ROOT/'cad/v26/slicer'/key
    with zipfile.ZipFile(next(folder.glob('*.3mf'))) as z:
        code=z.read('Metadata/plate_1.gcode').decode();main=E.fromstring(z.read('3D/3dmodel.model'))
        cfg=E.fromstring(z.read('Metadata/model_settings.config'));meshes=[]
        for item in main.findall('m:build/m:item',NS):
            obj=main.find("m:resources/m:object[@id='%s']"%item.get('objectid'),NS)
            parts=cfg.find("object[@id='%s']"%item.get('objectid'))
            for c in obj.findall('m:components/m:component',NS):
                oid=c.get('objectid');part=parts.find("part[@id='%s']"%oid)
                if part.get('subtype')!='normal_part':continue
                sub=E.fromstring(z.read(c.get(P+'path').lstrip('/')));mesh=sub.find("m:resources/m:object[@id='%s']/m:mesh"%oid,NS)
                vs=[transform(transform([float(v.get(a)) for a in 'xyz'],c.get('transform')),item.get('transform')) for v in mesh.findall('m:vertices/m:vertex',NS)]
                fs=[[int(t.get(a)) for a in ('v1','v2','v3')] for t in mesh.findall('m:triangles/m:triangle',NS)]
                meshes.append(trimesh.Trimesh(vs,fs,process=False))
    xyz=[0.,0.,0.];feat='';height=None;segments={}
    for line in code.splitlines():
        if line.startswith('; FEATURE:'):feat=line.split(':',1)[1].strip()
        elif line.startswith('; Z_HEIGHT:'):height=round(float(line.split(':')[1]),4)
        elif re.match(r'^G[0123] ',line):
            vals={k:float(v) for k,v in re.findall(r'([XYZE])([-+\d.]+)',line.split(';')[0])}
            dest=[vals.get(k,xyz[i]) for i,k in enumerate('XYZ')]
            if feat=='Bridge' and vals.get('E',0)>0 and height is not None and height>.3:
                segments.setdefault(height,[]).append((xyz[:2],dest[:2]))
            xyz=dest
    gaps=[]
    for h,segs in segments.items():
        regions=[]
        for mesh in meshes:
            section=mesh.section(plane_origin=[0,0,h-.3],plane_normal=[0,0,1])
            if section is None:continue
            occupied=Polygon()
            for points in section.discrete:
                if len(points)>=4:occupied=occupied.symmetric_difference(Polygon(points[:,:2]).buffer(0))
            regions.append(occupied)
        supported=unary_union(regions).buffer(.05)
        for a,b in segs:
            gap=LineString([a,b]).difference(supported)
            for g in getattr(gap,'geoms',[gap]):
                if g.length>.1:gaps.append(dict(gap_mm=round(g.length,3),layer_z_mm=h))
    result=dict(part=key,checked_bridge_layers=len(segments),longest_gaps=sorted(gaps,key=lambda g:g['gap_mm'],reverse=True)[:20],
        method='Actual placed mesh cross-sections 0.3 mm below each bridge. Internal infill credited as solid. Supports not credited. Straight extrusion segments only; not a physical print test.')
    (folder/'bridge-gap-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(key,result['longest_gaps'][:2],flush=True)
if __name__=='__main__':
    for key in sys.argv[1:]:main(key)
