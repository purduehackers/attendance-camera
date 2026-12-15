"""Locate actual support extrusion relative to the four case magnet posts."""
from pathlib import Path
import importlib.util,json,zipfile,xml.etree.ElementTree as E,hashlib
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v29'
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,str(ROOT/'cad/scripts'/file));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run():
 review=module('review29','review_magnetic_v29.py');verify=module('verify29','verify_magnetic_slices_v29.py')
 project=next((BASE/'slicer/01').glob('*.3mf'))
 with zipfile.ZipFile(project) as z:
  model=E.fromstring(z.read('3D/3dmodel.model'));ns=verify.N
  item=model.find('m:build/m:item',ns);obj=model.find(f"m:resources/m:object[@id='{item.get('objectid')}']",ns)
  component=obj.find('m:components/m:component',ns);pid=component.get('objectid')
  sub=E.fromstring(z.read(component.get(verify.P+'path').lstrip('/')))
  vertices=sub.find(f"m:resources/m:object[@id='{pid}']/m:mesh/m:vertices",ns)
  v=np.array([[float(p.get(a)) for a in 'xyz'] for p in vertices])
  v=verify.transform(verify.transform(v,component.get('transform')),item.get('transform'))
 mesh=trimesh.load(BASE/'stl/01-main-chassis.stl')
 offset=v.min(axis=0)-mesh.bounds[0]
 assert np.max(abs((v.max(axis=0)-v.min(axis=0))-mesh.extents))<.001
 code=(BASE/'slicer/01/plate_1.gcode').read_text()
 supports=[(np.array(a),np.array(b),f,e) for a,b,f,e in review.paths(code) if 'support' in f.lower()]
 rows=[]
 for x,z in ((10,-43),(210,-43),(10,78),(210,82.5)):
  center=np.array([x,z+55])+offset[:2];hits=[]
  for a,b,f,e in supports:
   ab=b[:2]-a[:2];length2=np.dot(ab,ab)
   t=np.clip(np.dot(center-a[:2],ab)/length2,0,1) if length2 else 0
   distance=np.linalg.norm(a[:2]+t*ab-center)
   if distance<8.2 and max(a[2],b[2])>3.4+offset[2]:hits.append((a.tolist(),b.tolist(),f,e))
  rows.append(dict(center_cad_xz_mm=[x,z],center_on_bed_xy_mm=center.tolist(),checked_radius_mm=8.2,support_segments_near_post=len(hits),support_filament_mm=sum(h[3] for h in hits)))
 bottom=mesh.triangles[np.all(abs(mesh.triangles[:,:,2])<.001,axis=1)]
 area=float(np.linalg.norm(np.cross(bottom[:,1]-bottom[:,0],bottom[:,2]-bottom[:,0]),axis=1).sum()/2)
 result=dict(project_sha256=hashlib.sha256(project.read_bytes()).hexdigest(),stl_sha256=hashlib.sha256((BASE/'stl/01-main-chassis.stl').read_bytes()).hexdigest(),gcode_sha256=hashlib.sha256(code.encode()).hexdigest(),mesh_bed_contact_mm2=area,mesh_bed_contact_fraction=area/(220*148),case_print_height_mm=float(mesh.extents[2]),posts=rows,all_posts_without_generated_support=all(not r['support_segments_near_post'] for r in rows),supports_were_enabled=True,physical_print_tested=False)
 (BASE/'flat-print-validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
 assert result['all_posts_without_generated_support'] and area>30000
if __name__=='__main__':run()
