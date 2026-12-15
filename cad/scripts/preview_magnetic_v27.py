"""Capture real Fusion solids, restoring visibility and leaving the full assembly."""
from pathlib import Path
import json
import adsk.core,adsk.fusion
OUT=Path(__file__).resolve().parents[1]/'v27'
def run(_context):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct)
 assert app.activeDocument.name.startswith('Attendance camera v27 - thin magnetic prototype')
 vp=app.activeViewport
 occurrences=list(d.rootComponent.allOccurrences)
 saved=[(o,o.isLightBulbOn) for o in occurrences]
 def set_view(name,eye,target,extent=None):
  c=vp.camera;c.cameraType=adsk.core.CameraTypes.OrthographicCameraType
  c.eye=adsk.core.Point3D.create(*[v/10 for v in eye]);c.target=adsk.core.Point3D.create(*[v/10 for v in target]);c.upVector=adsk.core.Vector3D.create(0,0,1)
  c.isSmoothTransition=False;c.isFitView=extent is None
  if extent:c.setExtents(*extent)
  vp.camera=c;vp.refresh();adsk.doEvents();vp.saveAsImageFile(str(OUT/name),1600,1100)
 def visibility(hide=(),frame=False):
  for o,on in saved:
   n=o.component.name
   o.isLightBulbOn=on and not n.startswith(hide)
   if n.startswith(('REF-Frame','REF-Glass')):o.isLightBulbOn=frame
   if n.startswith('REF-USB-C-plug-clearance'):o.isLightBulbOn=False
 try:
  visibility()
  set_view('flush-corner.png',(350,-350,270),(204,-40,84),(8,5.5))
  set_view('underside.png',(300,-300,-200),(110,0,10))
  set_view('rear.png',(320,360,210),(110,0,15))
  visibility(('02-magnetic-cover','F1-yellow-logo','F2-yellow-logo','REF-Magnet-cover'))
  set_view('cover-removed.png',(250,-400,250),(110,-5,20))
  set_view('camera-access.png',(170,150,120),(110,35,-35),(10,6.875))
  visibility(frame=True)
  set_view('mounted.png',(350,-350,190),(110,10,20))
 finally:
  visibility()
  set_view('assembly.png',(390,-600,270),(110,-5,18))
  assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v27.f3d')))
 print(json.dumps(dict(captured=['assembly','flush-corner','underside','rear','cover-removed','camera-access','mounted'])))
