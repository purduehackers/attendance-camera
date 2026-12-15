"""Capture native chamfer closeups and restore the assembled review view."""
from pathlib import Path
import sys
import adsk.core,adsk.fusion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import mmpt,V
OUT=Path(__file__).resolve().parents[1]/'v18'
def run(_context: str):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct)
 assert app.activeDocument.name=='Doorframe Camera - chamfered case v18'
 root=d.rootComponent;saved=[(o,o.isLightBulbOn) for o in root.occurrences]
 def view(name,eye,target,fit=True,extent=None):
  c=app.activeViewport.camera;c.cameraType=adsk.core.CameraTypes.OrthographicCameraType;c.eye=mmpt(*eye);c.target=mmpt(*target);c.upVector=V(0,0,1);c.isSmoothTransition=False;c.isFitView=fit
  if extent:c.setExtents(*extent)
  app.activeViewport.camera=c;app.activeViewport.saveAsImageFile(str(OUT/name),1400,1100)
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith('07 ')
 view('camera-cavity.png',(170,125,95),(84,8,-40))
 for o,on in saved:o.isLightBulbOn=on and not o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass'))
 view('chamfer-closeup.png',(350,-350,320),(148,-27,176),False,(8,6.3))
 view('assembly.png',(350,-350,220),(84,10,70))
 assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v18.f3d')))
 print('Captured native views and saved the assembled archive.')
