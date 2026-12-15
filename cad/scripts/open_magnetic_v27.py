"""Import verified STEP solids into a separate Fusion document; save native archive."""
from pathlib import Path
import json,math
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'cad/v27'
def run(_context):
 app=adsk.core.Application.get()
 opt=app.importManager.createSTEPImportOptions(str(OUT/'attendance-camera-v27.step'))
 doc=app.importManager.importToNewDocument(opt);doc.name='Attendance camera v27 - thin magnetic prototype'
 d=adsk.fusion.Design.cast(app.activeProduct);r=d.rootComponent
 # Explicitly label these as dimensions of a regenerable prototype, not a solved timeline.
 for k,v in json.loads((OUT/'parameters.json').read_text()).items():
  if isinstance(v,(int,float)):
   d.userParameters.add('v27_'+k,adsk.core.ValueInput.createByString(str(v)+' mm'),'mm','Regeneration parameter in build_magnetic_v27.py; imported solids are direct editable.')
 def walk(c):
  for o in c.occurrences:
   if 'REF-Frame' in o.component.name or 'REF-Glass' in o.component.name:o.isLightBulbOn=False
   walk(o.component)
 walk(r)
 assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v27.f3d')))
 vp=app.activeViewport;cam=vp.camera
 cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
 cam.eye=adsk.core.Point3D.create(39,-60,27);cam.target=adsk.core.Point3D.create(11,-.5,1.8);cam.upVector=adsk.core.Vector3D.create(0,0,1);cam.isFitView=True
 vp.camera=cam;vp.refresh();adsk.doEvents()
 vp.saveAsImageFile(str(OUT/'assembly.png'),1600,1100)
 print(json.dumps(dict(document=doc.name,archive=str(OUT/'attendance-camera-v27.f3d'),root_occurrences=r.occurrences.count)))
