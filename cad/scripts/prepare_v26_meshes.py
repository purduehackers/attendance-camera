"""Orient fresh v26 STLs and preserve logo placement relative to each parent."""
from pathlib import Path
import json,math,struct,sys
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v26'
sys.path.insert(0,str(ROOT/'scripts'))
from check_artifacts import check_mesh
triangles={};paths={};reports=[]
for path in sorted((BASE/'stl').glob('*.stl')):
 data=path.read_bytes();assert not data.startswith(b'Attendance camera v26'),'Use fresh Fusion exports'
 n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+50*n
 key=path.name.split('-')[0];paths[key]=path;tris=[]
 for i in range(n):
  f=struct.unpack_from('<12fH',data,84+50*i);vs=[tuple(f[j:j+3]) for j in (3,6,9)]
  if key in ('01','F1','F2'):vs=[(x,-z,y) for x,y,z in vs]
  elif key in ('02','R1','R2'):vs=[(x,z,-y) for x,y,z in vs]
  elif key=='04A':vs=[(x,-z,y) for x,y,z in vs]
  elif key=='04B':vs=[(x,-y,-z) for x,y,z in vs]
  elif key=='05':vs=[(y,z,x) for x,y,z in vs]
  elif key=='06':vs=[(x,-y,-z) for x,y,z in vs]
  elif key not in ('03','07'):raise ValueError(key)
  tris.append(vs)
 triangles[key]=tris
lows={k:[min(v[j] for t in ts for v in t) for j in range(3)] for k,ts in triangles.items()}
for k,ts in triangles.items():
 parent='01' if k.startswith('F') else ('02' if k.startswith('R') else k);low=lows[parent]
 high=[max(v[j] for t in ts for v in t) for j in range(3)];ownlow=lows[k]
 data=bytearray(b'Attendance camera v26 - mm - common origin for logo assemblies'.ljust(80,b' '))+struct.pack('<I',len(ts));area=0
 for tri in ts:
  a,b,c=[tuple(v[j]-low[j] for j in range(3)) for v in tri];u=[b[j]-a[j] for j in range(3)];v=[c[j]-a[j] for j in range(3)]
  normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);length=math.sqrt(sum(n*n for n in normal));assert length>0
  norm=[n/length for n in normal]
  if norm[2]<-math.sqrt(.5)-.001 and max(a[2],b[2],c[2])>.21:area+=length/2
  data+=struct.pack('<12fH',*norm,*a,*b,*c,0)
 paths[k].write_bytes(data);check_mesh(paths[k])
 reports.append(dict(id=k,file=paths[k].name,triangles=len(ts),size_mm=[round(high[j]-ownlow[j],3) for j in range(3)],parent=parent,
  shared_origin_mm=low,mesh_min_mm=[round(ownlow[j]-low[j],5) for j in range(3)],connected_components=1,closed_manifold=True,consistent_winding=True,
  downward_surface_area_over_45deg_mm2=round(area,2),overhang_metric_note='Geometric area only; includes printable holes/bridges and black recesses filled by yellow co-print bodies. Not support volume.'))
(BASE/'mesh-validation.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps(reports,indent=2))
