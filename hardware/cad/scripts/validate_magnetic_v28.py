"""Geometric checks on exported solids, independent from the builder."""
from pathlib import Path
import cadquery as cq
import json,math,itertools
from OCP.BRepAdaptor import BRepAdaptor_Surface
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'cad/v28'
def load(p):return cq.importers.importStep(str(p)).val()
def volume(a,b):return a.intersect(b).Volume()
def run():
 parts={p.stem:load(p) for p in (D/'parts').glob('*.step') if not p.name.startswith('00')}
 refs={p.stem:load(p) for p in (D/'references').glob('*.step')}
 report=dict(part_checks={},collisions=[],service=[],bores=[],optics={},notes=[])
 for n,s in parts.items():report['part_checks'][n]=dict(valid=s.isValid(),solids=len(s.Solids()),volume_mm3=round(s.Volume(),3))
 # Hard-part interference. Insert knurl/pilot interference is intentional, not tested here.
 for (a,s),(b,t) in itertools.combinations(parts.items(),2):
  v=volume(s,t)
  if v>1e-4:report['collisions'].append(dict(a=a,b=b,volume_mm3=v))
 functional={k:v for k,v in refs.items() if k.startswith(('Pi4','Camera','Battery','M5-knob','USB-C','Rubber-pad')) or k in ('Frame','Glass')}
 for a,s in parts.items():
  for b,t in functional.items():
   v=volume(s,t)
   if v>1e-4:report['collisions'].append(dict(a=a,b=b,volume_mm3=v))
 cover=parts['02-magnetic-cover'];fixed=[(n,s) for n,s in parts.items() if not n.startswith(('02','F'))]+list(functional.items())
 for d in (1,3,8,20,50,120):
  moving=cover.translate((0,-d,0));hits=[]
  for n,s in fixed:
   v=volume(moving,s)
   if v>1e-4:hits.append([n,round(v,3)])
  report['service'].append(dict(cover_travel_mm=d,collisions=hits))
 # Camera cap: lift its rear edge, withdraw the front tongues, then lift clear.
 cap=parts['05-camera-cap'];report['camera_cap_service']=[]
 fixed_cap=[(n,s) for n,s in parts.items() if n!='05-camera-cap']+list(functional.items())
 for angle,shift in [(0,(0,0,0)),(2,(0,0,0)),(4,(0,0,0)),(5,(0,0,0)),(5,(0,1,0)),(5,(0,3,0)),(5,(0,3,15))]:
  moving=cap.rotate((0,-14.2,-30),(1,-14.2,-30),angle).translate(shift);hits=[]
  for n,s in fixed_cap:
   v=volume(moving,s)
   if v>1e-4:hits.append([n,round(v,4)])
  report['camera_cap_service'].append(dict(rear_lift_degrees=angle,translation_mm=shift,collisions=hits))
 report['cover_seating']=dict(main_gap_mm=parts['01-main-chassis'].distance(cover),camera_cap_gap_mm=parts['01-main-chassis'].distance(cap))
 contacts=parts['01-main-chassis'].intersect(cap.translate((0,0,-.01))).Solids()
 report['camera_cap_seat_contacts']=[list(s.Center().toTuple()) for s in contacts if s.Volume()>1e-5]
 assert sum(p[1]<0 for p in report['camera_cap_seat_contacts'])>=2 and sum(p[1]>30 for p in report['camera_cap_seat_contacts'])>=2,'Camera cap needs front and rear positive seats'
 # Probe precisely the unchanged fit diameters, including full-depth passage.
 def bore(name,part,xyz,axis,r,h):
  probe=cq.Solid.makeCylinder(r-.02,h,cq.Vector(*xyz),cq.Vector(*axis))
  measured=[];direction=cq.Vector(*axis);origin=cq.Vector(*xyz)
  for f in parts[part].Faces():
   if f.geomType()!='CYLINDER':continue
   c=BRepAdaptor_Surface(f.wrapped).Cylinder();v=c.Axis().Direction();q=c.Location()
   if abs(abs(direction.dot(cq.Vector(v.X(),v.Y(),v.Z())))-1)>1e-6:continue
   if (cq.Vector(q.X(),q.Y(),q.Z())-origin).cross(direction).Length<.001:measured.append(round(2*c.Radius(),6))
  report['bores'].append(dict(name=name,nominal_diameter_mm=2*r,measured_coaxial_diameters_mm=sorted(set(measured)),nominal_cylinder_present=any(abs(d-2*r)<1e-4 for d in measured),blocked_volume_mm3=volume(parts[part],probe)))
 for x,z in [(213.5,69.5),(213.5,11.5),(164.5,69.5),(164.5,11.5)]:bore('Pi M2.5','01-main-chassis',(x,-24.5,z),(0,1,0),1.6,10)
 for x,y in [(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]:bore('Camera M2','01-main-chassis',(x,y,-55),(0,0,1),1.45,18)
 for i,x in enumerate((51,169)):
  for z in (-18,83.5):bore('Clamp M3',f'03-clamp-{i+1}',(x,-14,z),(0,1,0),2.35,8)
  bore('Clamp M5',f'03-clamp-{i+1}',(x,43.5,-24),(0,0,1),3.3,12)
 report['frame_profile_preservation']=[]
 for i,x in enumerate((51,169)):
  original=cq.Shape.importBrep(str(D/'references'/f'{17+i:03d}.brep')).translate((26,0,0))
  # Tile the complete protected region with 1 mm strips. A single wide coincident
  # Boolean gives an OCCT artifact here, despite matching volumes and boundaries.
  strips=[]
  for dx in range(-11,11):
   region=cq.Solid.makeBox(1,59.5,104.5,cq.Vector(x+dx,0,-24))
   old=original.intersect(region);new=parts[f'03-clamp-{i+1}'].intersect(region)
   strips.append(dict(x_mm=x+dx,original_mm3=old.Volume(),revised_mm3=new.Volume(),difference_mm3=old.cut(new).Volume()+new.cut(old).Volume()))
  report['frame_profile_preservation'].append(dict(clamp=i+1,protected_central_contact_region_mm=22,strips=strips,symmetric_difference_mm3=round(sum(s['difference_mm3'] for s in strips),6)))
 # Check actual surrounding plastic, not just a nominal clear bore.
 report['insert_seats']=[]
 def seat(name,part,xyz,axis,od,length,wall):
  p=cq.Vector(*xyz);v=cq.Vector(*axis)
  ring=cq.Solid.makeCylinder(od/2+wall,length,p,v).cut(cq.Solid.makeCylinder(od/2,length,p,v))
  missing=ring.cut(parts[part]).Volume()
  report['insert_seats'].append(dict(name=name,wall_checked_mm=wall,missing_plastic_mm3=round(missing,5)))
 for i,x in enumerate((51,169)):
  for z in (-18,83.5):seat('Clamp M3',f'03-clamp-{i+1}',(x,-13.9,z),(0,1,0),5,5.8,1.5)
 for x,z in [(213.5,69.5),(213.5,11.5),(164.5,69.5),(164.5,11.5)]:seat('Pi M2.5','01-main-chassis',(x,-24.4,z),(0,1,0),3.5,3.8,1.2)
 for x,y in [(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]:seat('Camera M2','01-main-chassis',(x,y,-40.9),(0,0,1),3.2,3.8,1.2)
 report['magnet_pockets']=[]
 for x,z in [(10,-43),(210,-43),(10,78),(210,82.5)]:
  for name,y in [('01-main-chassis',-55.8),('02-magnetic-cover',-59.1)]:
   probe=cq.Solid.makeCylinder(5.18,3.05,cq.Vector(x,y,z),cq.Vector(0,1,0))
   report['magnet_pockets'].append(dict(part=name,center_xz=[x,z],blocked_volume_mm3=round(volume(parts[name],probe),5)))
 for x in (88,132):
  for name,z in [('01-main-chassis',-35.34),('05-camera-cap',-32.2)]:
   probe=cq.Solid.makeCylinder(5.18,3.04,cq.Vector(x,43.5,z),cq.Vector(0,0,1))
   report['magnet_pockets'].append(dict(part=name,center_xy=[x,43.5],blocked_volume_mm3=round(volume(parts[name],probe),5)))
 # Verify the photographed rear defects are actually closed in the new solids.
 report['rear_closure']=[]
 for x,z in [(30,71),(90,71),(110,10),(110,50),(110,80),(137,75),(143,75),(149,75),(110,-35)]:
  probe=cq.Solid.makeBox(1,2,1,cq.Vector(x-.5,-17,z-.5))
  report['rear_closure'].append(dict(center_xz=[x,z],missing_plastic_mm3=round(probe.cut(parts['01-main-chassis']).Volume(),6)))
 report['strap_slots']=[]
 for x in (30,90):
  for z in (-18,65):
   probe=cq.Solid.makeBox(12,4,2,cq.Vector(x-6,-18,z-1))
   report['strap_slots'].append(dict(center_xz=[x,z],width_mm=14,height_mm=3,blocked_mm3=volume(parts['01-main-chassis'],probe)))
 report['magnet_post_roots']=[]
 for x,z in [(10,-43),(210,-43),(10,78),(210,82.5)]:
  core=cq.Solid.makeCylinder(7.4,34.7,cq.Vector(x,-52.1,z),cq.Vector(0,1,0))
  report['magnet_post_roots'].append(dict(center_xz=[x,z],outer_diameter_mm=15,missing_mm3=core.cut(parts['01-main-chassis']).Volume()))
 # Cone uses nominal 160 degree diagonal as a conservative circular envelope.
 # Entrance pupil is not dimensioned; this is only the reference lens-nose test.
 cone=cq.Solid.makeCone(.01,50*math.tan(math.radians(80)),50,cq.Vector(110,43.5,-55.01),cq.Vector(0,0,-1))
 hits=[]
 for n,s in list(parts.items())+[(n,s) for n,s in functional.items() if not n.startswith('Camera')]:
  v=volume(cone,s)
  if v>1e-4:hits.append([n,v])
 report['optics']=dict(nominal_diagonal_fov_deg=160,reference_lens_nose_z=-55,pupil_measured=False,cone_intersections=hits)
 # Front driver access to all Pi screws, with cover removed and battery installed.
 report['tool_access']=[]
 for x,z in [(213.5,69.5),(213.5,11.5),(164.5,69.5),(164.5,11.5)]:
  probe=cq.Solid.makeCylinder(3,55,cq.Vector(x,-85,z),cq.Vector(0,1,0))
  hits=[]
  for n,s in [('body',parts['01-main-chassis']),('battery',refs['Battery'])]:
   v=volume(probe,s)
   if v>1e-4:hits.append([n,v])
  report['tool_access'].append(dict(name='Pi front driver',center=[x,z],collisions=hits))
 # Clamp fasteners are above/below the electronics, accessible with a 4 mm shaft.
 for x in (51,169):
  for z in (-18,83.5):
   probe=cq.Solid.makeCylinder(2,64,cq.Vector(x,-85,z),cq.Vector(0,1,0));hits=[]
   for n,s in [('body',parts['01-main-chassis'])]+list(functional.items()):
    v=volume(probe,s)
    if v>1e-4:hits.append([n,v])
   report['tool_access'].append(dict(name='Clamp front driver',center=[x,z],collisions=hits))
 # Camera fasteners are accessed on the bench after lifting the service cap.
 for x,y in [(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]:
  probe=cq.Solid.makeCylinder(2.3,50,cq.Vector(x,y,-33.7),cq.Vector(0,0,1));hits=[]
  for n,s in [('body',parts['01-main-chassis'])]+[(n,s) for n,s in functional.items() if n not in ('Frame','Glass') and not n.startswith('Camera')]:
   v=volume(probe,s)
   if v>1e-4:hits.append([n,v])
  report['tool_access'].append(dict(name='Camera bench driver',center=[x,y],collisions=hits))
 # Physical installation remains to be proved on the desk.
 report['notes']=['No physical magnet force, fit, creep, heat, or optical test is represented by this report.','Battery envelope and lens extension are reference models, not a new physical measurement.']
 report['fastener_collisions']=[]
 for n,s in refs.items():
  if '-screw-' not in n:continue
  for other,t in list(parts.items())+list(functional.items()):
   v=volume(s,t)
   if v>1e-4:report['fastener_collisions'].append([n,other,round(v,5)])
 report['passed']=not report['collisions'] and all(not c['collisions'] for c in report['service']) and all(b['blocked_volume_mm3']<1e-4 and b['nominal_cylinder_present'] for b in report['bores']) and not report['optics']['cone_intersections'] and all(not x['collisions'] for x in report['tool_access']) and not report['fastener_collisions'] and all(s['missing_plastic_mm3']<1e-4 for s in report['insert_seats']) and all(s['blocked_volume_mm3']<1e-4 for s in report['magnet_pockets']) and all(not s['collisions'] for s in report['camera_cap_service']) and all(s['missing_plastic_mm3']<1e-4 for s in report['rear_closure']) and all(v<1e-5 for v in report['cover_seating'].values()) and all(s['symmetric_difference_mm3']<1e-4 for s in report['frame_profile_preservation'])
 report['passed']=report['passed'] and all(s['blocked_mm3']<1e-4 for s in report['strap_slots']) and all(s['missing_mm3']<1e-4 for s in report['magnet_post_roots'])
 (D/'geometry-validation.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report,indent=2))
if __name__=='__main__':run()
