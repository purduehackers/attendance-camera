"""Geometric checks on exported solids, independent from the builder."""
from pathlib import Path
import cadquery as cq
import json,math,itertools
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'cad/v27'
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
 functional={k:v for k,v in refs.items() if k.startswith(('Pi4','Camera','Battery','M5-knob','USB-C')) or k in ('Frame','Glass')}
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
 # Probe precisely the unchanged fit diameters, including full-depth passage.
 def bore(name,part,xyz,axis,r,h):
  probe=cq.Solid.makeCylinder(r-.02,h,cq.Vector(*xyz),cq.Vector(*axis))
  report['bores'].append(dict(name=name,nominal_diameter_mm=2*r,blocked_volume_mm3=volume(parts[part],probe)))
 for x,z in [(213.5,77.5),(213.5,19.5),(164.5,77.5),(164.5,19.5)]:bore('Pi M2.5','01-main-chassis',(x,-24.5,z),(0,1,0),1.6,10)
 for x,y in [(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]:bore('Camera M2','01-main-chassis',(x,y,-55),(0,0,1),1.45,18)
 for i,x in enumerate((51,169)):
  for z in (-18,65):bore('Clamp M3',f'03-clamp-{i+1}',(x,-14,z),(0,1,0),2.35,8)
  bore('Clamp M5',f'03-clamp-{i+1}',(x,43.5,-24),(0,0,1),3.3,12)
 # Check actual surrounding plastic, not just a nominal clear bore.
 report['insert_seats']=[]
 def seat(name,part,xyz,axis,od,length,wall):
  p=cq.Vector(*xyz);v=cq.Vector(*axis)
  ring=cq.Solid.makeCylinder(od/2+wall,length,p,v).cut(cq.Solid.makeCylinder(od/2,length,p,v))
  missing=ring.cut(parts[part]).Volume()
  report['insert_seats'].append(dict(name=name,wall_checked_mm=wall,missing_plastic_mm3=round(missing,5)))
 for i,x in enumerate((51,169)):
  for z in (-18,65):seat('Clamp M3',f'03-clamp-{i+1}',(x,-13.9,z),(0,1,0),5,5.8,1.5)
 for x,z in [(213.5,77.5),(213.5,19.5),(164.5,77.5),(164.5,19.5)]:seat('Pi M2.5','01-main-chassis',(x,-24.4,z),(0,1,0),3.5,3.8,1.2)
 for x,y in [(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]:seat('Camera M2','01-main-chassis',(x,y,-40.9),(0,0,1),3.2,3.8,1.2)
 report['magnet_pockets']=[]
 for x,z in [(10,-43),(210,-43),(10,78),(210,64)]:
  for name,y in [('01-main-chassis',-55.8),('02-magnetic-cover',-59.1)]:
   probe=cq.Solid.makeCylinder(5.18,3.05,cq.Vector(x,y,z),cq.Vector(0,1,0))
   report['magnet_pockets'].append(dict(part=name,center_xz=[x,z],blocked_volume_mm3=round(volume(parts[name],probe),5)))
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
 for x,z in [(213.5,77.5),(213.5,19.5),(164.5,77.5),(164.5,19.5)]:
  probe=cq.Solid.makeCylinder(3,55,cq.Vector(x,-85,z),cq.Vector(0,1,0))
  hits=[]
  for n,s in [('body',parts['01-main-chassis']),('battery',refs['Battery'])]:
   v=volume(probe,s)
   if v>1e-4:hits.append([n,v])
  report['tool_access'].append(dict(name='Pi front driver',center=[x,z],collisions=hits))
 # Physical installation remains to be proved on the desk.
 report['notes']=['No physical magnet force, fit, creep, heat, or optical test is represented by this report.','Battery envelope and lens extension are reference models, not a new physical measurement.']
 report['fastener_collisions']=[]
 for n,s in refs.items():
  if '-screw-' not in n:continue
  for other,t in list(parts.items())+list(functional.items()):
   v=volume(s,t)
   if v>1e-4:report['fastener_collisions'].append([n,other,round(v,5)])
 report['passed']=not report['collisions'] and all(not c['collisions'] for c in report['service']) and all(b['blocked_volume_mm3']<1e-4 for b in report['bores']) and not report['optics']['cone_intersections'] and all(not x['collisions'] for x in report['tool_access']) and not report['fastener_collisions'] and all(s['missing_plastic_mm3']<1e-4 for s in report['insert_seats']) and all(s['blocked_volume_mm3']<1e-4 for s in report['magnet_pockets'])
 (D/'geometry-validation.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report,indent=2))
if __name__=='__main__':run()
