"""Verify saved printer projects contain the current meshes, quantities and colors."""
from pathlib import Path
import json,hashlib,zipfile,xml.etree.ElementTree as E
import numpy as np
import trimesh
from scipy.spatial import cKDTree
BASE=Path(__file__).resolve().parents[1]/'v29'
N={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def transform(v,raw):
 a=np.array(list(map(float,raw.split())) if raw else [1,0,0,0,1,0,0,0,1,0,0,0])
 return v@a[:9].reshape(3,3)+a[9:]
def run():
 reports=[]
 for key in ('00','01','02','03','04','05','06'):
  project=next((BASE/'slicer'/key).glob('*.3mf'));matched=[];centers={};colors={}
  with zipfile.ZipFile(project) as z:
   assert z.testzip() is None
   main=E.fromstring(z.read('3D/3dmodel.model'));config=E.fromstring(z.read('Metadata/model_settings.config'))
   settings=json.loads(z.read('Metadata/project_settings.config'))
   assert settings['enable_support']=='1' and settings['support_threshold_angle']=='45'
   expected_printer='Bambu Lab H2D Pro' if key in ('01','02') else 'Bambu Lab A1 mini'
   assert settings['printer_model']==expected_printer
   assert all(float(v)==.4 for v in settings['nozzle_diameter'])
   for item in main.findall('m:build/m:item',N):
    oid=item.get('objectid');obj=main.find(f"m:resources/m:object[@id='{oid}']",N);cfg=config.find(f"object[@id='{oid}']")
    for component in obj.findall('m:components/m:component',N):
     pid=component.get('objectid');part=cfg.find(f"part[@id='{pid}']")
     assert part.get('subtype')=='normal_part', 'Unexpected support blocker or modifier'
     metadata={m.get('key'):m.get('value') for m in part.findall('metadata')};name=metadata['name'].removesuffix('.stl')
     sub=E.fromstring(z.read(component.get(P+'path').lstrip('/')))
     mesh=sub.find(f"m:resources/m:object[@id='{pid}']/m:mesh",N)
     vertices=np.array([[float(v.get(a)) for a in 'xyz'] for v in mesh.findall('m:vertices/m:vertex',N)])
     vertices=transform(vertices,component.get('transform'))
     triangles=mesh.findall('m:triangles/m:triangle',N)
     stl=BASE/'stl'/f'{name}.stl';expected=trimesh.load(stl)
     assert len(triangles)==len(expected.faces),(key,name,len(triangles),len(expected.faces))
     ac=(vertices.min(axis=0)+vertices.max(axis=0))/2;ec=expected.bounds.mean(axis=0)
     delta=cKDTree(expected.vertices-ec).query(vertices-ac)[0].max()
     assert delta<.001,(key,name,delta)
     centers[name]=(ac,ec);colors[name]=metadata.get('extruder','1')
     matched.append(dict(name=name,triangles=len(triangles),max_vertex_delta_mm=float(delta),stl_sha256=digest(stl)))
   expected_names={p.stem for p in (BASE/'stl').glob(key+'-*.stl')}
   if key=='02':
    expected_names|={'F1-yellow-logo','F2-yellow-logo'}
    ac,ec=centers['02-magnetic-cover']
    for logo in ('F1-yellow-logo','F2-yellow-logo'):
     lc,le=centers[logo]
     assert np.linalg.norm((lc-ac)-(le-ec))<.001,(logo,'alignment')
     assert colors[logo]=='2'
    assert colors['02-magnetic-cover']=='1'
   assert set(centers)==expected_names,(key,set(centers),expected_names)
  reports.append(dict(plate=key,printer=expected_printer,parts=matched,project_sha256=digest(project),colors=colors))
 (BASE/'slicer-geometry-validation.json').write_text(json.dumps(reports,indent=2)+'\n')
 print('All seven printer projects match current meshes, quantities, profiles and logo alignment.')
if __name__=='__main__':run()
