"""Capture real Fusion solids, restoring visibility and leaving the full assembly."""
from pathlib import Path
import json,time,math
import adsk.core,adsk.fusion
OUT=Path(__file__).resolve().parents[1]/'v29'
def run(_context):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct)
 assert app.activeDocument.name.startswith('Attendance camera v29 - thin magnetic prototype')
 vp=app.activeViewport
 ui=app.userInterface
 ui.commandDefinitions.itemById('SelectCommand').execute()
 ui.activeSelections.clear();d.activateRootComponent()
 effect=adsk.core.ListControlDefinition.cast(ui.commandDefinitions.itemById('ViewSelectionEffectCommand').controlDefinition)
 effect_saved=next((i for i in range(effect.listItems.count) if effect.listItems.item(i).isSelected),0)
 effect.listItems.item(3).isSelected=True
 env=adsk.core.ListControlDefinition.cast(ui.commandDefinitions.itemById('ViewEnvCommand').controlDefinition)
 grid=adsk.core.ListControlDefinition.cast(ui.commandDefinitions.itemById('ViewLayoutGridOnCommand').controlDefinition)
 env.listItems.item(3).isSelected=True;grid.listItems.item(1).isSelected=True
 occurrences=list(d.rootComponent.allOccurrences)
 poses=[(o,o.transform2.copy()) for o in occurrences]
 selectable=[(b,b.isSelectable) for o in occurrences for b in o.component.bRepBodies]
 for b,_ in selectable:b.isSelectable=False
 saved=[(o,o.isLightBulbOn) for o in occurrences]
 def set_view(name,eye,target,extent=None):
  c=vp.camera;c.cameraType=adsk.core.CameraTypes.OrthographicCameraType
  c.eye=adsk.core.Point3D.create(*[v/10 for v in eye]);c.target=adsk.core.Point3D.create(*[v/10 for v in target]);c.upVector=adsk.core.Vector3D.create(0,0,1)
  c.isSmoothTransition=False;c.isFitView=extent is None
  if extent:c.setExtents(*extent)
  vp.camera=c;vp.refresh()
  # Fusion fades visibility changes; wait for that transition before raster capture.
  deadline=time.monotonic()+1.0
  while time.monotonic()<deadline:adsk.doEvents();time.sleep(.05)
  vp.refresh();vp.saveAsImageFile(str(OUT/name),1600,1100)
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
  set_view('camera-cap-flush.png',(230,160,70),(110,25,-23),(13,8.9375))
  set_view('pod-flush-joint.png',(-45,95,20),(80,-14,-40),(8,5.5))
  visibility(('02-magnetic-cover','F1-yellow-logo','F2-yellow-logo','REF-Magnet-cover'))
  set_view('cover-removed.png',(250,-400,250),(110,-5,20))
  visibility(('02-magnetic-cover','F1-yellow-logo','F2-yellow-logo','03-clamp','04-pressure','05-camera-cap','06-camera-pod','REF-'))
  set_view('bare-chassis.png',(245,-430,220),(110,-12,18))
  # Actual solid poses illustrate the two print orientations, on a common Z=0 plane.
  for o,_ in saved:o.isLightBulbOn=o.component.name in ('01-main-chassis','06-camera-pod')
  for o,original in poses:
   n=o.component.name
   if n not in ('01-main-chassis','06-camera-pod'):continue
   m=original.copy()
   if n=='01-main-chassis':
    rot=adsk.core.Matrix3D.create();rot.setToRotation(-math.pi/2,adsk.core.Vector3D.create(1,0,0),adsk.core.Point3D.create(0,0,0));m.transformBy(rot)
   o.transform2=m;adsk.doEvents();b=o.boundingBox
   t=m.translation;t.x+=(0 if n=='01-main-chassis' else 25)-b.minPoint.x;t.y+=(0 if n=='01-main-chassis' else 3.5)-b.minPoint.y;t.z-=b.minPoint.z;m.translation=t;o.transform2=m
  set_view('print-layout.png',(450,-450,420),(155,65,12))
  set_view('post-wall-detail.png',(95,45,120),(10,128,26),(8,5.5))
  for o,m in poses:o.transform2=m
  visibility(('05-camera-cap','REF-Magnet-camera-cap'))
  set_view('camera-access.png',(190,150,100),(110,30,-35),(13,8.9375))
  visibility(('02-magnetic-cover','F1-yellow-logo','F2-yellow-logo','REF-Magnet-cover','REF-Battery','REF-Pi4','REF-USB-C'))
  set_view('pod-mount-access.png',(220,-400,100),(110,-14,-40),(15,10.3125))
  visibility(('REF-Battery','REF-Pi4','REF-USB-C'))
  for o,m in poses:
   n=o.component.name
   if n.startswith(('05-camera-cap','06-camera-pod','REF-Camera','REF-M2-screw','REF-M2-insert','REF-M3-insert-pod','REF-Magnet-camera')):
    moved=m.copy();t=moved.translation;t.y+=4;t.z+=2 if n.startswith(('05-camera-cap','REF-Magnet-camera-cap')) else 0;moved.translation=t;o.transform2=moved
  set_view('pod-exploded.png',(330,390,170),(110,20,0))
  for o,m in poses:o.transform2=m
  visibility(frame=True)
  set_view('mounted.png',(350,-350,190),(110,10,20))
 finally:
  for o,m in poses:o.transform2=m
  visibility()
  set_view('assembly.png',(390,-600,270),(110,-5,18))
  for b,state in selectable:b.isSelectable=state
  assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v29.f3d')))
  env.listItems.item(2).isSelected=True;grid.listItems.item(0).isSelected=True
  effect.listItems.item(effect_saved).isSelected=True
 print(json.dumps(dict(captured=['assembly','flush-corner','underside','rear','cover-removed','bare-chassis','camera-access','mounted'])))
