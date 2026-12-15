from pathlib import Path
import json,zipfile,re,sys
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import trimesh
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely.affinity import translate
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
root=Path(__file__).resolve().parents[2];audit=root/'output/v24/audit'
for tag in sys.argv[1:]:
 folder=(root/tag) if '/' in tag else audit/tag
 with zipfile.ZipFile(next(folder.glob('*.3mf'))) as z:code=z.read('Metadata/plate_1.gcode').decode()
 plate=json.loads((folder/'result.json').read_text())['sliced_plates'][0];bbox=plate['objects'][0]['bbox']
 revision=folder.parents[1].name if '/' in tag else ('v21' if tag.startswith('v21') else 'v20');key=folder.name if '/' in tag else (tag.split('-')[1] if revision=='v21' else tag[:2])
 mesh=trimesh.load_mesh(next((root/'cad'/revision/'stl').glob(key+'-*')))
 lo=mesh.bounds[0];shifts=[(o['bbox']['x']-lo[0],o['bbox']['y']-lo[1]) for o in plate['objects']]
 xyz=[0.,0.,0.];feat='';height=None;segments={}
 for line in code.splitlines():
  if line.startswith('; FEATURE:'):feat=line.split(':',1)[1].strip()
  elif line.startswith('; Z_HEIGHT:'):height=round(float(line.split(':')[1]),4)
  elif re.match(r'^G[0123] ',line):
   vals={k:float(v) for k,v in re.findall(r'([XYZE])([-+\d.]+)',line.split(';')[0])}
   dest=[vals.get(k,xyz[i]) for i,k in enumerate('XYZ')]
   if feat=='Bridge' and vals.get('E',0)>0 and height is not None and height>5:
    segments.setdefault(height,[]).append((xyz[:2],dest[:2]))
   xyz=dest
 gaps=[]
 for h,segs in segments.items():
  section=mesh.section(plane_origin=[0,0,h-.3],plane_normal=[0,0,1])
  if section is None:continue
  support=Polygon()
  for points in section.discrete:
   if len(points)<4:continue
   poly=Polygon(points[:,:2]).buffer(0)
   support=support.symmetric_difference(poly)
  support=unary_union([translate(support,xoff=x,yoff=y) for x,y in shifts])
  for a,b in segs:
   line=LineString([a,b]);unsupported=line.difference(support.buffer(.05))
   for geom in getattr(unsupported,'geoms',[unsupported]):
    if geom.length>.1:gaps.append(dict(gap_mm=round(geom.length,3),layer_z_mm=h,start_xy_mm=a,end_xy_mm=b))
 result=dict(project=tag,placed_objects=len(shifts),method='Straight bridge-extrusion segments minus the union of all placed mesh cross-sections 0.3 mm below the layer top, with 0.05 mm numerical buffer. Internal infill is treated as supported; not a physical bridge test.',checked_bridge_layers=len(segments),longest_gaps=sorted(gaps,key=lambda g:g['gap_mm'],reverse=True)[:20])
 (folder/'bridge-gap-review.json').write_text(json.dumps(result,indent=2)+'\n')
 print(tag,'max true gap',result['longest_gaps'][:3],flush=True)
