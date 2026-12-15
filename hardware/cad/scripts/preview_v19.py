"""Capture native assembly and bench-access views of the removable carrier."""
from pathlib import Path
import sys
import adsk.core,adsk.fusion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import mmpt,V
OUT=Path(__file__).resolve().parents[1]/'v19'
def run(_context: str):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct)
 assert app.activeDocument.name=='Doorframe Camera - removable electronics carrier v19'
 root=d.rootComponent
 # Establish a complete assembly view even if bodies were hidden during review.
 for o in root.occurrences:
  o.isLightBulbOn=not o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass'))
  for b in o.component.bRepBodies:b.isLightBulbOn=True
 saved=[(o,o.isLightBulbOn) for o in root.occurrences]
 def view(name,eye,target,fit=True,extent=None):
  c=app.activeViewport.camera;c.cameraType=adsk.core.CameraTypes.OrthographicCameraType;c.eye=mmpt(*eye);c.target=mmpt(*target);c.upVector=V(0,0,1);c.isSmoothTransition=False;c.isFitView=fit
  if extent:c.setExtents(*extent)
  app.activeViewport.camera=c;app.activeViewport.saveAsImageFile(str(OUT/name),1400,1100)
 carrier=('03 ','REFERENCE - Raspberry','REFERENCE - four M2.5','REFERENCE - Pi (','REFERENCE - INIU','REFERENCE - battery strap')
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith(carrier)
 view('carrier-loaded-front.png',(270,-300,260),(84,25,135))
 view('carrier-loaded-rear.png',(-190,300,230),(84,25,135))
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith(('03 ','REFERENCE - Raspberry','REFERENCE - four M2.5','REFERENCE - Pi ('))
 view('pi-bench-mounting.png',(240,-300,240),(84,15,130))
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith('03 ')
 view('empty-carrier.png',(-190,300,250),(84,25,135))
 for o,on in saved:o.isLightBulbOn=on and not o.component.name.startswith(('02 ','R1 ','R2 ','REFERENCE - measured frame','REFERENCE - glass'))
 view('rear-open.png',(280,380,220),(84,25,100))
 for o in root.occurrences:
  if o.component.name.startswith(('REFERENCE - INIU','REFERENCE - battery strap')):o.isLightBulbOn=False
 view('pi-mounts.png',(300,380,230),(84,20,125))
 for o,on in saved:o.isLightBulbOn=on and not o.component.name.startswith(('02 ','R1 ','R2 '))
 # Show the supported 70 mm service position before disconnecting the ribbon.
 moving=[(o,o.transform2.copy(),o.isGroundToParent) for o in list(root.occurrences) if o.component.name.startswith(carrier)]
 for o,m,grounded in moving:
  o.isGroundToParent=False;shift=m.copy();t=shift.translation;t.y+=7;shift.translation=t;o.transform2=shift
 if d.snapshots.hasPendingSnapshot:d.snapshots.add()
 view('carrier-service-position.png',(330,450,260),(84,50,100))
 for o,m,grounded in moving:o.transform2=m
 if d.snapshots.hasPendingSnapshot:d.snapshots.add()
 for o,m,grounded in moving:
  assert max(abs(a-b) for a,b in zip(o.transform2.asArray(),m.asArray()))<1e-8
  o.isGroundToParent=grounded
 # Camera study is retained for the otherwise unchanged module.
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith('07 ')
 view('camera-cavity.png',(170,125,95),(84,8,-40))
 for o,on in saved:o.isLightBulbOn=on and not o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass'))
 view('chamfer-closeup.png',(350,-350,320),(148,-27,176),False,(8,6.3))
 view('assembly.png',(350,-350,220),(84,10,70))
 view('glass-side.png',(-250,380,230),(84,10,70))
 view('bottom.png',(280,-260,-220),(84,15,20))
 for o in root.occurrences:
  if o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass')):o.isLightBulbOn=True
 view('mounted.png',(350,-320,240),(84,10,70))
 for o in root.occurrences:
  if o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass')):o.isLightBulbOn=False
 # Leave the live design in the useful rear-open assembly view.
 for o in root.occurrences:
  if o.component.name.startswith(('02 ','R1 ','R2 ')):o.isLightBulbOn=False
 view('rear-access-review.png',(240,400,230),(84,20,100))
 # Save and leave the complete assembly with its glass-side sliding lid visible.
 for o in root.occurrences:
  if o.component.name.startswith(('02 ','R1 ','R2 ')):o.isLightBulbOn=True
 view('rear-closed.png',(240,400,230),(84,20,100))
 assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v19.f3d')))
 print('Captured native bench assembly views and saved the complete assembly with its rear lid visible.')
