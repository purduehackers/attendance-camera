"""Replace awkward fixed mounts with a bench-assembled, rear-removable carrier."""
from pathlib import Path
import sys,json,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v19'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import component,box,color,NEW,JOIN,CUT
from build_upright_v5 import side_shape,ycircles
from build_simple_v7 import xy_poly,xz_poly
from build_sliding_v13 import hide_sketches
from build_clamped_v12 import band_profiles
from build_compact_v17 import xcirc
PI_DZ=2.3;BAT_DZ=4.6
PI_HOLES=[(x,z+PI_DZ) for x in (55.5,104.5) for z in (98.5,156.5)]

def run(_context: str):
 OUT.mkdir(exist_ok=True);app=adsk.core.Application.get();tm=adsk.fusion.TemporaryBRepManager.get()
 source=ROOT/'v18/attendance-camera-v18.f3d'
 doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
 doc.name='Doorframe Camera - removable electronics carrier v19';d=adsk.fusion.Design.cast(app.activeProduct);r=d.rootComponent
 case=next(o.component for o in r.occurrences if o.component.name.startswith('01 '))
 next(o for o in r.occurrences if o.component==case).isGroundToParent=True
 shell=case.bRepBodies.item(0).appearance
 oldbolts=next(o for o in r.occurrences if o.component.name.startswith('REFERENCE - eleven M3'))
 bolts=[(b.name,tm.copy(b)) for b in oldbolts.component.bRepBodies if b.boundingBox.minPoint.z*10 < 100];assert len(bolts)==9,len(bolts)
 metal=oldbolts.component.bRepBodies.item(0).appearance
 gold=next(o.component.bRepBodies.item(0).appearance for o in r.occurrences if o.component.name.startswith('REFERENCE - Pi ('))
 teal=next(o.component.bRepBodies.item(0).appearance for o in r.occurrences if o.component.name.startswith('REFERENCE - battery strap'))
 for o in list(r.occurrences):
  if o.component.name.startswith(('03 ','REFERENCE - Pi (','REFERENCE - Pi tray wall','REFERENCE - eleven M3','REFERENCE - battery strap')):assert o.deleteMe()
 for o in list(r.occurrences):
  dz=PI_DZ if o.component.name.startswith(('REFERENCE - Raspberry','REFERENCE - four M2.5')) else BAT_DZ if o.component.name.startswith('REFERENCE - INIU') else 0
  if dz:
   o.isGroundToParent=False
   m=o.transform2;t=m.translation;t.z+=dz/10;m.translation=t;o.transform2=m
 if d.snapshots.hasPendingSnapshot:d.snapshots.add()
 for prefix,zmin in [('REFERENCE - INIU',99.6),('REFERENCE - Raspberry',97.3),('REFERENCE - four M2.5',98.55)]:
  moved=next(o for o in r.occurrences if o.component.name.startswith(prefix))
  assert abs(min(b.boundingBox.minPoint.z*10 for b in moved.bRepBodies)-zmin)<1e-5,(prefix,zmin)
 # Remove the old sideways receivers and fixed battery furniture.
 for side in ('left','right'):
  box(case,side+' remove obsolete sideways tray receiver',2.4 if side=='left' else 154, -3.1,14 if side=='left' else 165.6,19.3,122.4,9.3,CUT)
  xcirc(case,side+' close obsolete external M3 entry',13,127,4.7,0 if side=='left' else 165.6,2.4,JOIN)
 for x,w,y in [(37.5,6,20.7),(124.5,6,20.7),(23,2.8,16.8),(143,2.8,16.8)]:
  box(case,'Remove fixed battery rail '+str(x),x,y,x+w,48.8,90.9,8.1,CUT)
 for x in (68,102):
  for y in (20,51.7):box(case,'Close obsolete case-floor strap slot '+str((x,y)),x,y,x+12,y+2.2,88.5,2.4,JOIN)
 # Two open runners locate the carrier and support its weight.
 for x in (42,120):side_shape(case,'Carrier support runner '+str(x),x,[(6.1,90.9),(12,96.8),(48,96.8),(48,90.9)],6,JOIN)
 # Rear-facing receivers with 45-degree roots; clear of the cartridge base.
 for side in ('left','right'):
  pts=[(2.2,11.2),(23,32),(23,42),(2.2,42)]
  if side=='right':pts=[(168-x,y) for x,y in pts][::-1]
  xy_poly(case,side+' rear-facing carrier receiver with 45 degree root',pts,96.2,9.3,JOIN)
  ycircles(case,side+' M3 full-through rear-facing bore',[(18 if side=='left' else 150,101)],4.7,10,32.1,CUT)
 box(case,'Clear Pi ports through the complete rear withdrawal path',50,15.9,110,54.2,184.4,1.4,CUT)
 # Low receivers end at Z105.5, leaving the cable route open above them.
 # One removable carrier. All its printable features grow from the bottom base.
 _,tray=component(r,'03 Removable Pi and battery carrier - PRINT 1')
 box(tray,'Flat carrier base',24.4,10,143.6,54,96.8,2.8,NEW)
 box(tray,'Simple continuous Pi mounting plate',51.5,16.8,108.5,19.2,96.8,66,JOIN)
 side_shape(tray,'45 degree Pi plate base root',51.5,[(14.8,99.6),(16.8,101.6),(19.2,101.6),(19.2,99.6)],57,JOIN)
 ycircles(tray,'Four standard Pi standoffs 8 mm OD',PI_HOLES,8,10,9.2,JOIN)
 for x in (51.5,100.5):
  side_shape(tray,'45 degree upper Pi boss support '+str(x),x,[(16.8,148),(10,154.8),(10,158.8),(19.2,158.8),(19.2,148)],8,JOIN)
 ycircles(tray,'Four M2.5 through pilots accessible from PCB face',PI_HOLES,4,9.9,9.4,CUT)
 for side in ('left','right'):
  pts=[(12,96.8),(28,96.8),(28,99.6),(25.9,99.6),(25.9,110),(12,110)]
  if side=='right':pts=[(168-x,z) for x,z in pts][::-1]
  xz_poly(tray,side+' rear-facing fastening ear clear of battery',pts,42.3,3,JOIN)
 ycircles(tray,'Two rear-facing M3 clearance holes',[(18,101),(150,101)],3.6,42.2,3.2,CUT)
 # Low locating edges; the two reusable straps provide retention.
 for x in (24.4,142.1):box(tray,'Battery side locator '+str(x),x,22.0,x+1.5,52.0,99.6,5,JOIN)
 for y in (20.4,52.4):box(tray,'Battery end stop '+str(y),24.4,y,143.6,y+1.6,99.6,4,JOIN)
 for x in (68,102):
  for y in (19.8,52.0):box(tray,'Bench-threadable 12 mm strap slot '+str((x,y)),x,y,x+12,y+2.0,96.7,7,CUT)
 color(tray,shell)
 # Preserve nine other M3 screws; turn the two M3x16 retainers toward the rear.
 _,bc=component(r,'REFERENCE - eleven M3 screws and washers (nine x10, two x16)')
 bf=bc.features.baseFeatures.add();bf.name='Preserved clamp and camera fasteners';bf.startEdit()
 for name,b in bolts:nb=bc.bRepBodies.add(b,bf);nb.name=name
 bf.finishEdit()
 for x in (18,150):
  ycircles(bc,'Carrier rear washer '+str(x),[(x,101)],7,45.3,.5,NEW)
  ycircles(bc,'Carrier rear M3x16 head '+str(x),[(x,101)],5.5,45.8,3,JOIN)
  ycircles(bc,'Carrier rear M3x16 shaft '+str(x),[(x,101)],3,29.8,16,JOIN)
 color(bc,metal)
 sites=[s for s in json.loads((ROOT/'v18/insert-sites.json').read_text()) if not s['component'].startswith(('REFERENCE - Pi (','REFERENCE - Pi tray wall'))]
 def insert(name,size,owner,x,y,z,direction,length,pilot,od):
  _,ic=component(r,name);ycircles(ic,name,[(x,z)],od or pilot,y,direction*length,NEW)
  ycircles(ic,'Thread bore',[(x,z)],2.7 if size=='M2.5' else 3.2,min(y,y+direction*length)-.01,length+.02,CUT);color(ic,gold)
  sites.append(dict(component=name,size=size,owner=owner,entry_mm=[x,y,z],axis='y',direction=direction,length_mm=length,pilot_mm=pilot,outer_diameter_mm=od))
 for x,z in PI_HOLES:insert('REFERENCE - Pi '+str((x,z))+' M2.5 insert','M2.5','03',x,10,z,1,5.7,4,4.6)
 for x in (18,150):insert('REFERENCE - Rear carrier '+str(x)+' M3 insert seat envelope','M3','01',x,42,101,-1,5.7,4.7,None)
 # The straps belong to the carrier and stay attached during rear withdrawal.
 outer,inner=band_profiles([(20.8,95.2),(20.8,174.1),(53,174.1),(53,95.2)],.75)
 for x in (74,108):
  _,sc=component(r,'REFERENCE - battery strap '+str(x));side_shape(sc,'Carrier strap envelope',x-5,outer,10);side_shape(sc,'Strap opening',x-5.1,inner,10.2,CUT)
  box(sc,'Accessible top closure overlap',x-5,26,x+5,46,174.85,1.5,JOIN);color(sc,teal)
 hide_sketches(r)
 if d.snapshots.hasPendingSnapshot:d.snapshots.add()
 for o in r.occurrences:
  if 'PRINT' in o.component.name:assert o.component.bRepBodies.count==1 and o.component.bRepBodies.item(0).isSolid,(o.component.name,o.component.bRepBodies.count)
 health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState];assert not health,health
 layout=json.loads((ROOT/'v18/layout.json').read_text());layout.update(revision='v19',stack='Pi and strapped battery withdraw together on one rear-removable carrier',pi_mount_centers_xz_mm=PI_HOLES,pi_mount='Four M2.5 x 10 screws; inserts enter PCB-facing side on bench',pi_tray_outer_x_mm=[12,156],camera_ribbon_length_mm=290,connected_service_travel_mm=70,battery_bounds_mm={'x':[26.5,141.5],'y':[22.4,51.4],'z':[99.6,172.6]},pi_translation_z_mm=PI_DZ,battery_translation_z_mm=BAT_DZ,carrier_base_z_mm=[96.8,99.6],carrier_mount_centers_xz_mm=[[18,101],[150,101]],carrier_fastener_direction='Straight through open rear; two M3x16 with washers',insert_access='Carrier M3 installed from open rear; Pi M2.5 from PCB side on bench; remaining opposite-side entries unchanged',source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),assembly_order=['Install inserts in empty parts','Bolt Pi to carrier on bench','Thread straps, seat and strap battery on bench; connect USB lead','Route/disconnect CSI as required before moving carrier','Slide complete carrier through open rear and tighten two rear-facing M3x16 screws','Slide rear lid down; mount on frame'])
 (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n');(OUT/'insert-sites.json').write_text(json.dumps(sites,indent=2)+'\n')
 for name in ('hardware.json','reference-preservation.json','chamfer-validation.json'):
  data=json.loads((ROOT/'v18'/name).read_text())
  if isinstance(data,dict):data['revision']='v19'
  if name=='hardware.json':data['Pi_tray_outer_width_mm']=144;data['carrier_mount']='Two rear-facing M3x16 screws with washers'
  if name=='chamfer-validation.json':
   data={k:data[k] for k in ('revision','front_chamfer_mm','side_cutout_chamfer_mm','chamfers')}
   data['note']='Chamfer creation records inherited from v18; v19 changes the internal case mounts and carrier.'
  (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
 assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v19-working.f3d')))
 print(json.dumps({'document':doc.name,'healthy':True,'parts':[(o.component.name,o.component.bRepBodies.count) for o in r.occurrences if 'PRINT' in o.component.name]}))
