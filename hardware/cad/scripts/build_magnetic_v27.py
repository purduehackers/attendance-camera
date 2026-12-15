"""Thin v27 enclosure, mm. Run with python -P to avoid inspect.py shadowing.

Explicit printable construction: upright open chassis, face-down L-cover,
side-down clamps. Functional boards stay attached when the magnetic cover opens.
"""
from pathlib import Path
import json, math, hashlib
import cadquery as cq
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'cad/v27';REF=OUT/'references'
P=dict(width=220.,front=-60.,cover_inner=-56.,chassis_front=-55.8,rear=-14.5,
       bottom=-55.,top=90.,cover_top=93.,wall=3.,camera_x=110.,camera_y=43.5,
       magnet_diameter=10.,magnet_thickness=3.,magnet_pocket_diameter=10.4,
       magnet_pocket_depth=3.15,cover_clearance=.4,M3_pilot=4.7,
       M2_pilot=2.9,M25_pilot=3.2,clamp_centers=[51.,169.],clamp_mount_z=[-18.,65.])
V=cq.Vector
def box(x0,y0,z0,x1,y1,z1):return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(x,y,z,r,h,axis=(0,0,1)):return cq.Solid.makeCylinder(r,h,V(x,y,z),V(*axis))
def rr(x0,y0,z0,x1,y1,z1,r=3,along='Z'):
 s=cq.Workplane().newObject([box(x0,y0,z0,x1,y1,z1)])
 return s.edges('|'+along).fillet(r).val() if r else s.val()
def poly(points,vec):
 w=cq.Wire.makePolygon([V(*p) for p in points]+[V(*points[0])])
 return cq.Solid.extrudeLinear(w,[],V(*vec))
def fuse(shapes):
 s=shapes[0]
 for a in shapes[1:]:s=s.fuse(a)
 return s.clean()
def ref(i):return cq.Shape.importBrep(str(REF/f'{i:03d}.brep'))
def bounds(s):
 b=s.BoundingBox();return [round(v,4) for v in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]]
def export(s,path):cq.exporters.export(s,str(path))
def mesh(s,path):s.exportStl(str(path),tolerance=.035,angularTolerance=.1)
def onbed(s,rot=None):
 if rot:s=s.rotate((0,0,0),rot[0],rot[1])
 b=s.BoundingBox();return s.translate((-b.xmin,-b.ymin,-b.zmin))
def teardrop_y(x,y,z,r,length):
 # Circular magnet seating region with a hidden 45-degree roof relief.
 circle=cyl(x,y,z,r,length,(0,1,0))
 a=r/math.sqrt(2)
 roof=poly([(x-a,y,z+a),(x,y,z+r*math.sqrt(2)),(x+a,y,z+a)],(0,length,0))
 return circle.fuse(roof)
def run():
 OUT.mkdir(parents=True,exist_ok=True)
 for folder in ('parts','stl','references'):(OUT/folder).mkdir(exist_ok=True)
 parts={};refs={}
 # Upright tray, open at the room-facing front and at the top.
 # Shared XZ silhouette defines BOTH sides of the seam. No independent lid radius.
 envelope=rr(0,-61,-55,220,59,93,6,'Y')
 outer=box(0,-55.8,-55,220,-14.5,93).intersect(envelope)
 body=outer.cut(box(3,-60,-52,217,-17.5,100))
 # Camera pocket forms one continuous underside with the chassis floor.
 pocket=rr(85,-20,-55,135,58,-28.2,4)
 pocket=pocket.cut(box(88,-24,-52,132,55,-20))
 body=body.fuse(pocket)
 # Opening for the cover's integral camera roof and accessible ribbon route.
 # Continue the concealed rear service/vent opening to the top: no 44 mm lintel.
 body=body.cut(box(87.6,-18,-48,132.4,-14,100))
 # Print-through lens flare: shallow opening, no roof to support.
 flare=cq.Solid.makeCone(11,8.5,3.1,V(110,43.5,-55.05),V(0,0,1))
 body=body.cut(flare)
 camholes=[(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]
 for x,y in camholes:
  body=body.fuse(cyl(x,y,-52,3.2,15))
  body=body.cut(cyl(x,y,-55.1,1.45,18.2))
 # Battery rails connect to the floor; the central roof can slide beneath them.
 for x in (18,78):
  body=body.fuse(box(x-6,-48.5,-52,x+6,-17.4,-13))
 body=body.fuse(box(5,-48.5,-52,7,-17.4,3))
 # Straps and the left datum locate the pack; no floating end-stop over the roof.
 # Paired strap slots: roof relief stays inside, behind the battery.
 for x in (30,90):
  for z in (-17,71):
   opening=poly([(x-6,-18,z-1.5),(x+6,-18,z-1.5),(x+6,-18,z+1.5),(x,-18,z+7.5),(x-6,-18,z+1.5)],(0,4,0))
   body=body.cut(opening)
 # Pi port side faces inward. Supports have continuous printable roots.
 piholes=[(213.5,77.5),(213.5,19.5),(164.5,77.5),(164.5,19.5)]
 for x,z in piholes:
  boss=cyl(x,-24.5,z,4,7.2,(0,1,0))
  # About 55 degrees above the bed avoids a marginal, exactly-45-degree underside.
  root=poly([(x-4,-17.4,z-14.2),(x-4,-24.5,z-4),(x-4,-24.5,z),(x-4,-17.4,z)],(8,0,0))
  body=body.fuse(boss).fuse(root)
  body=body.cut(cyl(x,-24.6,z,1.6,10.2,(0,1,0)))
 # Four magnetic pairs. Tall rails support their islands from the bed.
 mags=[(10,-43),(210,-43),(10,78),(210,64)]
 body=body.fuse(box(2.5,-55.8,-52,17.5,-50.6,90))
 body=body.fuse(box(202.5,-55.8,-52,217.5,-50.6,-32))
 body=body.fuse(box(202.5,-55.8,56,217.5,-50.6,74))
 body=body.fuse(poly([(202.5,-55.8,56),(217.5,-55.8,34.5),(217.5,-55.8,56)],(0,5.2,0)))
 for x,z in mags:body=body.cut(teardrop_y(x,-55.81,z,5.2,3.16))
 # New clamp attachment through the front spine: standard M3 x 10.
 for x in P['clamp_centers']:
  for z in P['clamp_mount_z']:
   body=body.fuse(cyl(x,-14.5,z,4.5,.5,(0,1,0)))
   body=body.cut(cyl(x,-18,z,1.8,4.1,(0,1,0)))
   body=body.cut(cyl(x,-21,z,3.15,3.5,(0,1,0)))
 # Small vertical vents bridge only 2.5 mm. Tether slots live in the back wall.
 for x in (136,142,148):
  body=body.cut(box(x,-18,67,x+2.5,-14,84))
 for z in (15,30,45):body=body.cut(box(216.5,-42,z,221,-39.5,z+11))
 # Thumb peel point is on the hidden lower seam, not the front fascia.
 body=body.cut(cyl(110,-55.8,-54.5,5,2,(0,1,0)))
 body=body.intersect(envelope).clean();parts['01-main-chassis']=body
 # Cover is one print: clean front, top closure, and camera-pocket roof.
 cover=rr(0,-60,-55,220,-56,93,6,'Y')
 cover=cq.Workplane().newObject([cover]).faces('<Y').edges().chamfer(.6).val()
 # Inset top closure is flush with the side and rear rim, separated by 0.3 mm.
 cover=cover.fuse(box(3.3,-56,90,216.7,-17.8,93))
 cover=cover.fuse(box(88,-56,-28,132,55,-25))
 # Passive locating lip takes shear; magnets provide normal retention only.
 for x in (18,199.6):cover=cover.fuse(box(x,-56,-35,x+2.4,-50,65))
 cover=cover.fuse(box(20,-56,-51.6,200,-50,-49.6))
 for x,z in mags:cover=cover.cut(cyl(x,-59.15,z,5.2,3.2,(0,1,0)))
 # Ventilate above Pi; roof and side vents have short printable spans.
 for x in range(165,212,6):cover=cover.cut(box(x,-48,90,x+2.5,-24,94))
 cover=cover.intersect(envelope)
 # Actual approved PH artwork, reused as solid yellow inlays, no logo bridges.
 for i,key in [(10,'F1-yellow-logo'),(11,'F2-yellow-logo')]:
  s=ref(i).translate((26,-20.8,-46.75))
  cover=cover.cut(s);parts[key]=s
 parts['02-magnetic-cover']=cover.clean()
 # Existing measured hook profile and M5 fit retained. Fill obsolete top holes.
 for i,x in enumerate(P['clamp_centers']):
  s=ref(17+i).translate((26,0,0))
  for dx in (-7,7):s=s.fuse(cyl(x+dx,44,80.5,2.35,8))
  for z in P['clamp_mount_z']:s=s.cut(cyl(x,-14.1,z,2.35,8.2,(0,1,0)))
  parts[f'03-clamp-{i+1}']=s.clean()
  parts[f'04-pressure-shoe-{i+1}']=ref(19+i).translate((26,0,0))
 # Accurate old hardware models, rigidly repositioned.
 for i in range(8):refs[f'Pi4-{i}']=ref(i).rotate((0,0,0),(0,1,0),180).translate((269,-34.5,178.3))
 for i in (8,9):refs[f'Camera-{i-8}']=ref(i).translate((26,43.5,2.7))
 refs['Battery']=ref(15).translate((-18.5,-70.9,-112.6))
 refs['USB-C-plug-clearance']=box(125,-33,65.3,160,-23,74.3)
 for i in (30,31):refs[f'M5-knob-{i-30}']=ref(i).translate((26,0,0))
 for j,(x,z) in enumerate(mags):
  refs[f'Magnet-cover-{j}']=cyl(x,-59.1,z,5,3,(0,1,0))
  refs[f'Magnet-body-{j}']=cyl(x,-55.7,z,5,3,(0,1,0))
 # Source screw positions are regenerated to match the new mounting direction.
 for j,(x,z) in enumerate(piholes):
  refs[f'M25-screw-{j}']=cyl(x,-26.1,z,1.25,10,(0,1,0)).fuse(cyl(x,-28.6,z,2.25,2.5,(0,1,0)))
  refs[f'M25-insert-{j}']=cyl(x,-24.5,z,1.75,4,(0,1,0)).cut(cyl(x,-24.51,z,1.25,4.02,(0,1,0)))
 for j,(x,y) in enumerate(camholes):
  refs[f'M2-screw-{j}']=cyl(x,y,-43.8,1,8).fuse(cyl(x,y,-35.8,1.9,2))
  refs[f'M2-insert-{j}']=cyl(x,y,-41,1.6,4).cut(cyl(x,y,-41.1,1,4.2))
 for i,x in enumerate(P['clamp_centers']):
  for j,z in enumerate(P['clamp_mount_z']):
   refs[f'M3-screw-{i}-{j}']=cyl(x,-17.5,z,1.5,10,(0,1,0)).fuse(cyl(x,-20.5,z,2.75,3,(0,1,0)))
   refs[f'M3-insert-{i}-{j}']=cyl(x,-14,z,2.5,6,(0,1,0)).cut(cyl(x,-14.1,z,1.5,6.2,(0,1,0)))
 refs['Frame']=box(-5,0,0,225,59,51).fuse(box(-5,27,51,225,61,78))
 refs['Glass']=box(-5,61,78,225,63,180)
 # Coupon: check magnet clearance/adhesion and the M3 pilot fit.
 coupon=box(0,0,0,66,24,6)
 for x,d in ((11,10.2),(30,10.4),(49,10.6)):coupon=coupon.cut(cyl(x,12,2.85,d/2,3.2))
 coupon=coupon.cut(cyl(60,12,-.1,2.35,6.2))
 export(coupon,OUT/'parts/00-fit-coupon.step');mesh(coupon,OUT/'stl/00-fit-coupon.stl')
 # CAD exports and deterministic print orientations.
 manifest=[];assy=cq.Assembly(name='Attendance-camera-v27-thin-magnetic')
 for name,s in parts.items():
  assert s.isValid() and len(s.Solids())==1,(name,s.isValid(),len(s.Solids()))
  export(s,OUT/'parts'/f'{name}.step');s.exportBrep(str(OUT/'parts'/f'{name}.brep'))
  rot=((1,0,0),90) if name.startswith(('02','F')) else (((0,1,0),90) if name.startswith('03') else None)
  sp=onbed(s,rot);mesh(sp,OUT/'stl'/f'{name}.stl')
  color=cq.Color(1,.8,0) if name.startswith('F') else cq.Color(.09,.10,.11)
  assy.add(s,name=name,color=color)
  manifest.append(dict(name=name,bounds_mm=bounds(s),volume_mm3=s.Volume(),print_bounds_mm=bounds(sp),rotation=rot))
 for name,s in refs.items():
  export(s,REF/f'{name}.step')
  col=cq.Color(.16,.4,.25) if name.startswith(('Pi','Camera-0')) else cq.Color(.5,.5,.52)
  if name in ('Battery',):col=cq.Color(.12,.13,.14)
  if name=='Frame':col=cq.Color(.65,.55,.43)
  if name=='Glass':col=cq.Color(.6,.85,.9,.3)
  assy.add(s,name='REF-'+name,color=col)
 assy.export(str(OUT/'attendance-camera-v27.step'))
 (OUT/'parameters.json').write_text(json.dumps(P,indent=2))
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
 (OUT/'build.json').write_text(json.dumps(dict(cadquery_version=cq.__version__,source_v26_sha256=hashlib.sha256((ROOT/'cad/v26/attendance-camera-v26.step').read_bytes()).hexdigest(),printable_body_count=len(parts),black_piece_count=6,magnet_count=8,physical_fit_tested=False),indent=2))
 print(json.dumps(manifest,indent=2),flush=True)
 return parts,refs
if __name__=='__main__':run()
