"""Validate the native v25 solids, service paths and cable/tool envelopes; export."""
from pathlib import Path
import sys,json,math,hashlib,importlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v26'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import mmpt,V
from validate_v12 import collisions
from v13_geometry import filleted_path
FILES={'01':'01-integral-front-case.stl','02':'02-glass-side-sliding-lid.stl','03':'03-electronics-carrier.stl',
 '04A':'04A-camera-spine.stl','04B':'04B-camera-plate.stl','05':'05-doorframe-clamp-print-two.stl','06':'06-pressure-shoe-print-two.stl','07':'07-camera-block.stl',
 'F1':'F1-front-yellow-logo-square.stl','F2':'F2-front-yellow-logo-main.stl','R1':'R1-rear-yellow-logo-square.stl','R2':'R2-rear-yellow-logo-main.stl'}

def run(_context: str):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
 assert app.activeDocument.name=='Doorframe Camera - split carrier and A1 Mini v26'
 layout=json.loads((OUT/'layout.json').read_text());sourcehash=hashlib.sha256((ROOT/'scripts/build_split_v26.py').read_bytes()).hexdigest()
 health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState];assert not health,health
 prints=[o for o in root.occurrences if 'PRINT' in o.component.name];unique={o.component.name.split(' ')[0]:o for o in prints}
 assert len(prints)==14 and len(unique)==12
 for o in prints:assert o.component.bRepBodies.count==1 and o.component.bRepBodies.item(0).isSolid,(o.name,o.component.bRepBodies.count)
 sites=json.loads((OUT/'insert-sites.json').read_text());owners={s['component']:s['owner'] for s in sites if s['outer_diameter_mm'] is not None}
 raw=collisions(d,list(root.occurrences));expected=[];bad=[]
 for h in raw:
  ok=any(owners.get(h[a])==h[b].split(' ')[0] for a,b in [('one','two'),('two','one')])
  (expected if ok else bad).append(h)
 (OUT/'assembly-interference.json').write_text(json.dumps({'unexpected':bad,'intentional_insert_contacts':expected},indent=2)+'\n')
 assert not bad,bad;assert len(expected)==23,len(expected)
 tm=adsk.fusion.TemporaryBRepManager.get();cache={}
 items=[(o.component.name,b.name,tm.copy(b)) for o in root.occurrences for b in o.bRepBodies]
 def bounds(b):
  hit=cache.get(id(b))
  if hit is not None and hit[0] is b:return hit[1:]
  bb=b.boundingBox;lo=bb.minPoint.asArray();hi=bb.maxPoint.asArray();cache[id(b)]=(b,lo,hi);return lo,hi
 def box(lo,hi):
  ob=adsk.core.OrientedBoundingBox3D.create(mmpt(*[(a+b)/2 for a,b in zip(lo,hi)]),V(1,0,0),V(0,1,0),*[(b-a)/10 for a,b in zip(lo,hi)])
  b=tm.createBox(ob);cache[id(b)]=(b,[v/10 for v in lo],[v/10 for v in hi]);return b
 def inter(a,b):
  al,ah=bounds(a);bl,bh=bounds(b)
  if not all(al[i]<bh[i]-1e-8 and bl[i]<ah[i]-1e-8 for i in range(3)):return 0
  out=tm.copy(a);assert tm.booleanOperation(out,tm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType);return out.volume*1000
 def moved(b,delta):
  lo,hi=bounds(b);q=tm.copy(b);m=adsk.core.Matrix3D.create();dv=[v/10 for v in delta];m.translation=V(*dv);assert tm.transform(q,m)
  cache[id(q)]=(q,[v+dd for v,dd in zip(lo,dv)],[v+dd for v,dd in zip(hi,dv)]);return q
 def select(prefixes):return [(n,b) for n,_,b in items if n.startswith(prefixes)]
 def excluding(prefixes):return [(n,bn,b) for n,bn,b in items if not n.startswith(prefixes)]
 motions=[]
 def motion(name,moving,fixed,poses):
  hits=[]
  for delta in poses:
   for mn,b in moving:
    q=moved(b,delta)
    for fn,fbn,f in fixed:
     vol=inter(q,f)
     if vol>1e-4:hits.append(dict(pose_mm=delta,moving=mn,fixed=fn,fixed_body=fbn,volume_mm3=vol))
    cache.pop(id(q),None)
   if hits:break
  motions.append(dict(test=name,positions=len(poses),interference=hits))
  (OUT/'motion-validation.json').write_text(json.dumps(motions,indent=2)+'\n');assert not hits,motions[-1]
 motion('Rear lid and yellow inlays slide completely upward',select(('02 ','R1 ','R2 ')),excluding(('02 ','R1 ','R2 ')),[(0,0,z) for z in range(0,121,2)])
 rear=('02 ','R1 ','R2 ','REFERENCE - measured frame','REFERENCE - glass')
 bat='REFERENCE - INIU';straps='REFERENCE - battery strap'
 pi_group=('03 ','REFERENCE - Raspberry','REFERENCE - four M2.5','REFERENCE - Pi (')
 carrier_group=pi_group+(bat,straps)
 carrier_bolts=[(n,b) for n,_,b in items if n.startswith('REFERENCE - eleven M3') and bounds(b)[0][2]>9.5]
 noncarrier_bolts=[(n,bn,b) for n,bn,b in items if n.startswith('REFERENCE - eleven M3') and bounds(b)[0][2]<9.5]
 motion('Two rear-facing carrier screws withdraw through the open rear',carrier_bolts,excluding(rear+('REFERENCE - eleven M3',))+noncarrier_bolts,[(0,y,0) for y in range(0,41,2)])
 motion('Complete strapped Pi and battery carrier withdraws through rear',select(carrier_group),excluding(rear+('REFERENCE - eleven M3',)+carrier_group)+noncarrier_bolts,[(0,y,0) for y in range(0,141,2)])
 motion('On bench the unstrapped battery lifts clear of its carrier',select(bat),[(n,bn,b) for n,bn,b in items if n.startswith(pi_group)],[(0,0,z) for z in range(0,101,2)])
 motion('Bench PCB lifts off its four standoffs after screws removed',select('REFERENCE - Raspberry'),[(n,bn,b) for n,bn,b in items if n.startswith(('03 ','REFERENCE - Pi ('))],[(0,-y,0) for y in range(0,31,2)])
 camrefs=tuple(s['component'] for s in sites if s['owner'] in ('04A','04B'))
 motion('Camera PCB fits on carrier before block is installed',select('REFERENCE - Waveshare'),[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B ',)+camrefs)],[(0,0,-z) for z in range(0,41,2)])
 motion('Camera block fits over PCB and lens',select('07 '),[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B ','REFERENCE - Waveshare','REFERENCE - four M2 x 8')+camrefs)],[(0,0,-z) for z in range(0,41,2)])
 group=('REFERENCE - two M3 joint','04A ','04B ','07 ','REFERENCE - Waveshare','REFERENCE - four M2 x 8')+camrefs
 module=select(group)+[(n,b) for n,_,b in items if n.startswith('REFERENCE - eleven M3') and bounds(b)[1][2]<0]
 motion('Camera module drops out through bottom after shelf screws removed',module,excluding(group+('REFERENCE - eleven M3','REFERENCE - measured frame','REFERENCE - glass')),[(0,0,-z) for z in range(0,161,2)])
 fixed=excluding(('06 ','REFERENCE - six rubber','REFERENCE - purchased M5'))
 motion('Pressure shoes retract',select('06 '),fixed,[(0,0,-z/2) for z in range(8)])
 motion('M5 knobs retract',select('REFERENCE - purchased M5'),fixed,[(0,0,-z) for z in range(5)])
 mount=[]
 for n,bn,b in items:
  if n.startswith(('REFERENCE - measured frame','REFERENCE - glass')):continue
  dz=-3.5 if n.startswith('06 ') or (n.startswith('REFERENCE - six rubber') and 'Pressure shoe' in bn) else (-4 if n.startswith('REFERENCE - purchased M5') else 0)
  mount.append((n,moved(b,(0,0,dz))))
 motion('Released assembly withdraws from measured frame',mount,[(n,bn,b) for n,bn,b in items if n.startswith(('REFERENCE - measured frame','REFERENCE - glass'))],[(0,-y,0) for y in range(0,121,4)])
 def probes(ps,targets):
  hits=[]
  for label,lo,hi in ps:
   p=box(lo,hi)
   for n,bn,b in targets:
    v=inter(p,b)
    if v>1e-4:hits.append(dict(probe=label,component=n,body=bn,volume_mm3=v))
   cache.pop(id(p),None)
  return hits
 fingers=[]
 for cx in (25,143):
  for sgn in (-1,1):
   xx=cx+sgn*19;fingers.append((str((cx,sgn)),[xx-6,37.5,-66],[xx+6,49.5,-35.5]))
 fh=probes(fingers,items);assert not fh,fh
 # Regression checks for the rail slots, partial slopes and thin rear camera lip.
 shapechecks=[]
 housing=[b for n,_,b in items if n.startswith('01 ')]
 for x in (8.5,159.3):
  for z in (100.5,115,123,127,131,160,180,186.5):
   p=box([x,57.5,z],[x+.2,57.7,z+.2]);volume=sum(inter(p,b) for b in housing)
   assert abs(volume-.008)<1e-5,(x,z,'continuous rail',volume)
   shapechecks.append(dict(test='continuous triangular rail',x_mm=x,z_mm=z,material_volume_mm3=volume))
 for x in (8,159.8):
  p=box([x,47,140],[x+.2,47.2,140.2]);volume=sum(inter(p,b) for b in housing)
  assert volume<1e-5,('old rectangular rail stem remains',x,volume)
  shapechecks.append(dict(test='old rectangular rail stem removed',x_mm=x,material_volume_mm3=volume))
 p=box([65,40,-55],[103,55,-30]);volume=sum(inter(p,b) for n,_,b in items if n.startswith('07 '))
 assert abs(volume-14250)<1e-3,('filled rear base',volume)
 shapechecks.append(dict(test='rear camera base is filled through height',material_volume_mm3=volume))
 for dy in (-.6,.6):
  total=sum(inter(moved(b,(0,dy,0)),h) for _,b in select('02 ') for h in housing)
  assert total>1,('seated lid lacks depth stop',dy,total)
  shapechecks.append(dict(test='seated lid restrained across its depth',dy_mm=dy,blocked_volume_mm3=total))
 (OUT/'rail-base-validation.json').write_text(json.dumps(shapechecks,indent=2)+'\n')
 # Every pilot is through; validate opposite-side insertion corridors on empty parts.
 checks=[]
 for s in sites:
  target=[b for n,_,b in items if n.startswith(s['owner']+' ')];idx={'x':0,'y':1,'z':2}[s['axis']]
  rad={'M2':3,'M2.5':4,'M3':4,'M5':5}[s['size']];entry=s['entry_mm'];end=entry[:];end[idx]-=s['direction']*40
  lo=[min(a,b)-rad for a,b in zip(entry,end)];hi=[max(a,b)+rad for a,b in zip(entry,end)];lo[idx]=min(entry[idx],end[idx]);hi[idx]=max(entry[idx],end[idx])
  p=tm.createCylinderOrCone(mmpt(*entry),rad/10,mmpt(*end),rad/10);v=sum(inter(p,b) for b in target);assert v<1e-4,(s['component'],'insert tool',v)
  insert=next(b for n,_,b in items if n==s['component']);overlap=sum(inter(insert,b) for b in target)
  if s['outer_diameter_mm'] is not None:
   nom=math.pi/4*(s['outer_diameter_mm']**2-s['pilot_mm']**2)*s['length_mm'];assert .94*nom<overlap<1.01*nom,(s,overlap,nom)
  else:assert overlap<1e-4,(s,overlap)
  depth=32 if s['owner']=='01' else (9.2 if s['owner']=='03' else (12 if s['size']=='M5' else (7.5 if s['owner'] in ('04A','04B') and 'Carrier shelf' not in s['component'] else 8)))
  a=entry[:];b=entry[:];a[idx]-=.1*s['direction'];b[idx]+=(depth+.1)*s['direction']
  bore=tm.createCylinderOrCone(mmpt(*a),(s['pilot_mm']-.02)/20,mmpt(*b),(s['pilot_mm']-.02)/20)
  bore_hit=sum(inter(bore,body) for body in target);assert bore_hit<1e-4,(s['component'],'through bore',bore_hit)
  checks.append(dict(component=s['component'],size=s['size'],pilot_mm=s['pilot_mm'],through_depth_mm=depth,through_bore_interference_mm3=bore_hit,installation_tip_diameter_mm=rad*2,installation_tip_interference_mm3=v,knurl_overlap_mm3=overlap,actual_M3_insert_fit_verified=False if s['size']=='M3' else None))
 (OUT/'heatset-validation.json').write_text(json.dumps({'insert_count':23,'checks':checks,'M3_bore_mm':4.7,'M3_insert_outside_diameter_unspecified':False,'through_holes':True,'physical_pullout_tested':False},indent=2)+'\n')
 # Check selected insert lengths against actual modeled screw shaft envelopes.
 # These are geometric engagement lengths, not pullout/load certification.
 stacks=[]
 for site in sites:
  idx={'x':0,'y':1,'z':2}[site['axis']];entry=site['entry_mm']
  end=entry[idx]+site['direction']*site['length_mm'];il,ih=sorted((entry[idx],end))
  diameter=float(site['size'][1:]);matches=[]
  for name,bodyname,body in items:
   if not name.startswith(('REFERENCE - eleven M3','REFERENCE - two M3 joint screws','REFERENCE - four M2','REFERENCE - purchased M5')):continue
   for face in body.faces:
    cyl=adsk.core.Cylinder.cast(face.geometry)
    if not cyl or abs(cyl.radius*20-diameter)>1e-5:continue
    axis=cyl.axis.asArray();origin=[v*10 for v in cyl.origin.asArray()]
    if abs(abs(axis[idx])-1)>1e-5:continue
    if any(abs(origin[j]-entry[j])>.01 for j in range(3) if j!=idx):continue
    bb=face.boundingBox;lo=bb.minPoint.asArray()[idx]*10;hi=bb.maxPoint.asArray()[idx]*10
    engagement=max(0,min(ih,hi)-max(il,lo))
    if engagement>0:matches.append(dict(screw_component=name,body=bodyname,engagement_mm=engagement,shaft_interval_mm=[lo,hi]))
  assert matches,('No engaged shaft',site)
  best=max(matches,key=lambda m:m['engagement_mm'])
  assert best['engagement_mm']>=diameter,('Engagement below one nominal thread diameter',site,best)
  stacks.append(dict(insert=site['component'],thread=site['size'],insert_length_mm=site['length_mm'],**best))
 (OUT/'screw-engagement-validation.json').write_text(json.dumps(stacks,indent=2)+'\n')
 # Cable exits battery's right end; descend outside the pack before turning toward Pi.
 cable=[]
 for z in (109.6,139.6,172.6):
  pts=[[141.5,36.9,z],[154.5,36.9,z]]
  if z>123:pts.append([154.5,36.9,108.5])
  pts.extend([[154.5,6.8,108.5],[144.1,6.8,108.5]])
  path=filleted_path(pts,8,.75)
  pp=[('35 x 16 x 10 mm USB-C overmold',[109.1,1.8,100.5],[144.1,11.8,116.5])]
  for i,(a,b) in enumerate(zip(path,path[1:])):
   if i<12 and min(a[0],b[0])<143.6:continue
   pp.append((f'Cable {i}',[min(a[j],b[j])-2 for j in range(3)],[max(a[j],b[j])+2 for j in range(3)]))
  hits=probes(pp,items);length=sum(math.dist(a,b) for a,b in zip(path,path[1:]))+42
  cable.append(dict(exit_height_mm=z,total_length_mm=round(length,2),remaining_of_185mm_mm=round(185-length,2),interference=hits));assert not hits,cable[-1];assert length<185,cable[-1]
 # A swept AABB encloses every position of each cable segment continuously.
 # This is stricter and much cheaper than thousands of sampled BRep booleans.
 sweep=[(label,lo,[hi[0],hi[1]+140,hi[2]]) for label,lo,hi in pp]
 sweep_hits=probes(sweep,excluding(rear+('REFERENCE - eleven M3',)+carrier_group)+noncarrier_bolts)
 motions.append(dict(test='Connected USB lead withdraws with loaded carrier',continuous_sweep_mm=[0,140,0],method='Conservative swept segment boxes',interference=sweep_hits))
 (OUT/'motion-validation.json').write_text(json.dumps(motions,indent=2)+'\n');assert not sweep_hits,sweep_hits
 (OUT/'cable-clearance.json').write_text(json.dumps({'revision':'v26','supplied_lead_mm':185,'route_is_external':False,'scenarios':cable,'full_CSI_connector_route_verified':False},indent=2)+'\n')
 # Tool access is checked with the battery/Pi fitted and the lid removed.
 toolchecks=[]
 def tool(name,start,end,diam,targets):
  probe=tm.createCylinderOrCone(mmpt(*start),diam/20,mmpt(*end),diam/20)
  hits=[dict(component=n,body=bn,volume_mm3=v) for n,bn,b in targets if (v:=inter(probe,b))>1e-4]
  toolchecks.append(dict(test=name,start_mm=start,end_mm=end,diameter_mm=diam,interference=hits))
  assert not hits,toolchecks[-1]
 rear_targets=excluding(rear+('REFERENCE - eleven M3',))+noncarrier_bolts
 for x in (18,150):
  tool('Rear carrier screw: 100 mm straight driver shaft',[x,48.8,101],[x,148.8,101],8,rear_targets)
  tool('Rear carrier screw: full-size handle outside case',[x,90,101],[x,170,101],24,rear_targets)
 bench=[(n,bn,b) for n,bn,b in items if n.startswith(('03 ','REFERENCE - Raspberry','REFERENCE - Pi (',bat,straps))]
 for x,z in layout['pi_mount_centers_xz_mm']:
  tool('Pi mounting screw: straight bench driver',[x,5.9,z],[x,-94.1,z],6,bench)
  tool('Pi mounting screw: handle on bench',[x,-24.1,z],[x,-104.1,z],20,bench)
 # Remaining fasteners are checked in their actual installation order.
 open_case=excluding(rear+carrier_group+('REFERENCE - eleven M3',))
 for x in (69,99):
  tool('Camera shelf screw through roof opening with carrier removed',[x,0,94.4],[x,0,194.4],8,open_case)
 for x in (18,32,136,150):
  tool('Clamp screw short hex-key leg with carrier removed',[x,44,94.4],[x,44,112.4],3,open_case)
  tool('Clamp screw hex-key arm through open rear',[x,44,112.4],[x,124,112.4],3,open_case)
 camera_bench=[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B ','REFERENCE - Waveshare')+camrefs)]
 for x,y in layout['camera_mount_centers_xy_mm']:
  tool('Camera PCB screw on bench before block is fitted',[x,y,-41.7],[x,y,-121.7],4,camera_bench)
 camera_block=[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B ','07 ','REFERENCE - Waveshare','REFERENCE - four M2 x 8')+camrefs)]
 for x,y in layout['camera_block_mounts_xy_mm']:
  tool('Camera block screw through its driver well on bench',[x,y,-41.7],[x,y,-121.7],6,camera_block)
 # New joint is assembled on the bench with a short L-key, before fitting block.
 joint_targets=[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B ')+camrefs)]
 for x in (66,102):
  tool('Carrier joint short hex-key leg',[x,-1,-20.5],[x,-1,-2.5],3,joint_targets)
  tool('Carrier joint hex-key arm rearward',[x,-1,-2.5],[x,79,-2.5],3,joint_targets)
 plate_refs=tuple(s['component'] for s in sites if s['owner']=='04B')
 motion('Camera plate unplugs from locating tabs on bench',select(('04B ',)+plate_refs),[(n,bn,b) for n,bn,b in items if n.startswith('04A ')],[(0,0,-z/2) for z in range(0,21)])
 # The ribbon slot stays open through the joint; do not claim full CSI routing.
 slot=probes([('Existing CSI entry through split joint',[75.05,-11.05,-30.95],[92.95,-9.45,-23.95]),
              ('New open-back ribbon channel',[75.05,-7.65,-16.95],[92.95,-6.05,88.45]),
              ('Low ribbon turn window',[75.05,-11.05,-27.45],[92.95,3.95,-17.05])],[(n,bn,b) for n,bn,b in items if n.startswith(('04A ','04B '))])
 assert not slot,slot
 (OUT/'joint-clearance.json').write_text(json.dumps(dict(CSI_joint_groove_interference=slot,locating_tab_side_clearance_mm=.25),indent=2)+'\n')
 (OUT/'tool-access-validation.json').write_text(json.dumps(toolchecks,indent=2)+'\n')
 # Actual native sloped faces and coplanar rear datums.
 anglechecks={}
 for key in ('01','02'):
  slopes=[]
  for f in unique[key].component.bRepBodies.item(0).faces:
   pl=adsk.core.Plane.cast(f.geometry)
   if pl and abs(pl.normal.z)<1e-7 and abs(abs(pl.normal.x)-abs(pl.normal.y))<1e-7 and abs(pl.normal.x)>.5:slopes.append(round(math.degrees(math.atan2(abs(pl.normal.x),abs(pl.normal.y))),5))
  assert len(slopes)>=2,(key,slopes);anglechecks[key]=slopes
 for key in ('01','02'):
  assert abs(unique[key].component.bRepBodies.item(0).boundingBox.maxPoint.y*10-58.4)<1e-5
 cam=next(o for o in root.occurrences if o.component.name.startswith('REFERENCE - Waveshare'));direction=V(0,0,1);direction.transformBy(cam.transform2);assert list(direction.asArray())==[0,0,-1]
 spheres=[round(f.geometry.radius*10,6) for f in unique['07'].component.bRepBodies.item(0).faces if adsk.core.Sphere.cast(f.geometry)]
 assert 31.2 in spheres and 34 not in spheres,spheres
 for k in ('F1','F2','R1','R2'):
  bb=unique[k].component.bRepBodies.item(0).boundingBox;assert abs((bb.maxPoint.y-bb.minPoint.y)*10-.8)<1e-5
 parts=[dict(id=k,name=o.component.name,file=FILES[k],quantity=sum(p.component==o.component for p in prints),volume_cm3=o.component.bRepBodies.item(0).volume) for k,o in sorted(unique.items())]
 report=dict(revision='v26',health_warnings=health,interference=bad,intentional_insert_contacts=expected,parts=parts,
  installed_print_count=14,unique_print_count=12,black_installed_prints=10,yellow_logo_bodies=4,motion_checks=motions,
  finger_access_interference=fh,frame_mm=layout['frame_mm'],width_mm=168,glass_side_common_plane_y_mm=58.4,rail_face_angles_deg=anglechecks,
  camera_direction=direction.asArray(),camera_internal_spherical_radius_mm=31.2,external_dome=False,pi_fasteners='M2.5 x 10',M3_through_bore_mm=4.7,
  rail_side_notches=False,full_triangular_rails=True,filled_camera_base_height_mm=34,Pi_tray_M3_screw_length_mm=16,rear_facing_carrier_fasteners=True,bench_assembled_electronics_carrier=True,M3_insert_outside_diameter_unspecified=False,model_builder_sha256=sourcehash,physical_fit_tested=False,physical_load_or_warp_tested=False,
  reference_note='Battery and camera preserved; Pi PCB preserved, USB-C simplified envelope corrected from 12.6 to 9.0 mm width against official drawing outline.')
 (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
 if _context=='check_only':
  print(json.dumps({'native_checks':'passed','motions':len(motions),'tool_checks':len(toolchecks),'exported':False}));return
 (OUT/'stl').mkdir(exist_ok=True);ex=d.exportManager
 for k,o in sorted(unique.items()):
  opt=ex.createSTLExportOptions(o.component,str(OUT/'stl'/FILES[k]));opt.isBinaryFormat=True;opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits;assert ex.execute(opt)
 assert ex.execute(ex.createSTEPExportOptions(str(OUT/'attendance-camera-v26.step')))
 def view(name,eye,target=(84,10,70),fit=True,extent=None):
  vc=app.activeViewport.camera;vc.cameraType=adsk.core.CameraTypes.OrthographicCameraType;vc.eye=mmpt(*eye);vc.target=mmpt(*target);vc.upVector=V(0,0,1);vc.isSmoothTransition=False;vc.isFitView=fit
  if extent:vc.setExtents(*extent)
  app.activeViewport.camera=vc;app.activeViewport.saveAsImageFile(str(OUT/name),1400,1100)
 saved=[(o,o.isLightBulbOn) for o in root.occurrences]
 for o in root.occurrences:
  if o.component.name.startswith(('REFERENCE - measured frame','REFERENCE - glass')):o.isLightBulbOn=False
 view('assembly.png',(350,-350,220));view('glass-side.png',(-250,380,230));view('bottom.png',(280,-260,-220),(84,15,20))
 for o in root.occurrences:
  if o.component.name.startswith(rear):o.isLightBulbOn=False
 view('rear-open.png',(-230,370,250))
 for o in root.occurrences:
  if o.component.name.startswith((bat,straps)):o.isLightBulbOn=False
 view('pi-mounts.png',(300,380,230),(84,20,125))
 for o in root.occurrences:o.isLightBulbOn=o.component.name.startswith('07 ')
 view('camera-cavity.png',(170,125,95),(84,8,-40),False,(11,9))
 for o,on in saved:o.isLightBulbOn=on
 view('mounted.png',(350,-320,240));assert ex.execute(ex.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v26.f3d')))
 print(json.dumps({'native_checks':'passed','parts':len(parts),'installed_bodies':len(prints),'motions':len(motions),'cable':cable,'output':str(OUT)}))
