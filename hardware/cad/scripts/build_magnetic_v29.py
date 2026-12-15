"""Thin v29 enclosure, mm. Run with python -P to avoid inspect.py shadowing.

Flat-back chassis and separate screw-on camera pod; flush magnetic covers.
Chassis prints back down, cover face down, camera pod base down, cap top down.
"""
from pathlib import Path
import json, hashlib
import cadquery as cq
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'cad/v29';REF=OUT/'references'
P=dict(width=220.,front=-60.,cover_inner=-56.,chassis_front=-55.8,rear=-14.,
       bottom=-55.,top=90.,cover_top=93.,wall=3.,back_wall=3.5,camera_x=110.,camera_y=43.5,
       magnet_diameter=10.,magnet_thickness=3.,magnet_pocket_diameter=10.4,
       magnet_pocket_depth=3.15,cover_clearance=.4,M3_pilot=4.7,
       M2_pilot=2.9,M25_pilot=3.2,clamp_centers=[51.,169.],clamp_mount_z=[-18.,83.5],
       exposed_chamfer=.8,seam_chamfer=.3,camera_width=64.,camera_cap_z=-28.2,
       magnet_post_diameter=15.,pi_shift_z=-8.,strap_slot_width=14.,strap_slot_height=3.,
       pod_front=-14.,pod_seam=0.,pod_mount_x=[88.,132.],pod_mount_z=-43.,
       pod_locating_clearance=.3)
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
def finish(s,selector,amount):
 return cq.Workplane().newObject([s]).faces(selector).edges().chamfer(amount).val()
def finish_selected(s,predicate,amount):
 edges=[e for e in s.Edges() if predicate(e.BoundingBox())]
 assert edges,'No edges selected for finishing'
 return cq.Workplane().newObject([s]).newObject(edges).chamfer(amount).val()
def capsule_z(x,y0,y1,z0,z1,width):
 r=width/2
 return box(x-r,y0+r,z0,x+r,y1-r,z1).fuse(cyl(x,y0+r,z0,r,z1-z0)).fuse(cyl(x,y1-r,z0,r,z1-z0)).clean()
def run():
 OUT.mkdir(parents=True,exist_ok=True)
 for folder in ('parts','stl','references'):(OUT/folder).mkdir(exist_ok=True)
 parts={};refs={}
 # Tray with a genuinely coplanar back. The former 0.5 mm clamp lands are absorbed
 # into a 3.5 mm rear wall, so they cannot suspend the backplate above the bed.
 # Shared XZ silhouette defines BOTH sides of the seam. No independent lid radius.
 envelope=rr(0,-61,-55,220,59,93,6,'Y')
 outer=box(0,-55.8,-55,220,-14,93).intersect(envelope)
 outer=finish(outer,'>Y',.8)
 outer=finish(outer,'<Y',.3)
 body=outer.cut(box(3,-60,-52,217,-17.5,100))
 # Separate pod: same rounded outline, lens location and flush cap height.
 # Square full-width mating face against the case; only the exposed rear corners
 # are rounded. Do not chamfer the mating face into a visible V-shaped gap.
 pocket_outer=rr(78,-14,-55,142,58,-28.2,4).fuse(box(78,-14,-55,142,-10,-28.2)).clean()
 pocket=finish_selected(pocket_outer,lambda b:(abs(b.zmin+55)<1e-5 and abs(b.zmax+55)<1e-5 or abs(b.zmin+28.2)<1e-5 and abs(b.zmax+28.2)<1e-5) and b.ymin>53,.8)
 pocket=pocket.cut(rr(81,-10.8,-52,139,55,-20,1.2))
 # Concealed cable passage and a shallow rectangular register locate the pod.
 # The receiving recess stays inside the flat chassis back; it adds no feet.
 passage=rr(101,-18,-44,119,-5,-40,1,'Y')
 body=body.cut(passage)
 body=body.cut(rr(99.5,-15.5,-46.3,120.5,-13.9,-37.7,1.5,'Y'))
 register=rr(99.8,-15.2,-46,120.2,-13.9,-38,1.2,'Y').cut(passage)
 pocket=pocket.fuse(register).cut(passage)
 # Print-through lens flare: shallow opening, no roof to support.
 flare=cq.Solid.makeCone(11,8.5,3.1,V(110,43.5,-55.05),V(0,0,1))
 pocket=pocket.cut(flare)
 camholes=[(99.5,36.35),(99.5,49.85),(120.5,36.35),(120.5,49.85)]
 for x,y in camholes:
  pocket=pocket.fuse(cyl(x,y,-52,3.2,15))
  pocket=pocket.cut(cyl(x,y,-55.1,1.45,18.2))
 # Camera cap magnet pillars are outside the PCB and its four mounting bosses.
 for x in (88,132):
  pocket=pocket.fuse(cyl(x,43.5,-52,7.5,19.8))
  pocket=pocket.cut(cyl(x,43.5,-35.35,5.2,3.25))
 # Two floor-grown round columns carry M3 inserts and also seat the cap's front.
 # Screw heads are accessible from inside the main case, beneath the battery.
 for x in P['pod_mount_x']:
  land=cyl(x,-10,-52,5.5,19.8).intersect(pocket_outer)
  pocket=pocket.fuse(land).fuse(cyl(x,-14,-43,4.5,.3,(0,1,0)))
  pocket=pocket.cut(cyl(x,-14.1,-43,2.35,8.3,(0,1,0)))
  body=body.cut(cyl(x,-17.6,-43,1.8,3.7,(0,1,0)))
 # The cap tongues now locate entirely in the detachable pod.
 for x in (101,113):pocket=pocket.cut(box(x-.3,-12.9,-31.35,x+6.3,-10.7,-29.15))
 parts['06-camera-pod']=pocket.clean()
 # Two belts pass through four simple slots in the rear wall. No internal loops,
 # battery shelf, or small locating blocks: the straps wrap above and below the pack.
 for x in (30,90):
  for z in (-18,65):body=body.cut(rr(x-7,-18,z-1.5,x+7,-13.9,z+1.5,1,'Y'))
 # Back-down printing needs only ordinary cylindrical Pi standoffs.
 # Moving the board down 8 mm clears the new upper-right full-depth magnet post.
 piholes=[(213.5,69.5),(213.5,11.5),(164.5,69.5),(164.5,11.5)]
 for x,z in piholes:
  boss=cyl(x,-24.5,z,4,7.2,(0,1,0))
  body=body.fuse(boss)
  body=body.cut(cyl(x,-24.6,z,1.6,10.7,(0,1,0)))
 # Round magnet posts run continuously from the mating face into the back wall.
 # Their 15 mm outer diameter matches the width of the former magnet lands.
 mags=[(10,-43),(210,-43),(10,78),(210,82.5)]
 for x,z in mags:
  body=body.fuse(cyl(x,-55.8,z,7.5,38.4,(0,1,0)))
  # Full-height D-shaped root into the adjacent side wall, not a separate pillar
  # joined only to the backplate. This web is vertical in the flat print pose.
  x0,x1=(2.5,x) if x<110 else (x,217.5)
  body=body.fuse(box(x0,-55.8,z-7.5,x1,-17.4,z+7.5))
 for x,z in mags:body=body.cut(cyl(x,-55.81,z,5.2,3.16,(0,1,0)))
 # Positive seating stops preserve the nominal seam under magnetic attraction.
 # The circular post rims seat the cover, avoiding separate rectangular stops.
 for x,z in mags:
  stop=cyl(x,-56,z,7.5,.21,(0,1,0)).cut(cyl(x,-56.01,z,5.5,.24,(0,1,0)))
  body=body.fuse(stop)
 # New clamp attachment through the front spine: standard M3 x 10.
 for x in P['clamp_centers']:
  for z in P['clamp_mount_z']:
   body=body.cut(cyl(x,-18,z,1.8,4.1,(0,1,0)))
   body=body.cut(cyl(x,-21,z,3.15,3.5,(0,1,0)))
 # Ventilation is grouped on the side and top; no scattered rear vents.
 for z in (15,30,45):
  vent=box(216.5,-42,z+1.25,221,-39.5,z+9.75).fuse(cyl(216.5,-40.75,z+1.25,1.25,4.5,(1,0,0))).fuse(cyl(216.5,-40.75,z+9.75,1.25,4.5,(1,0,0)))
  body=body.cut(vent)
 # Thumb peel point is on the hidden lower seam, not the front fascia.
 body=body.cut(cyl(110,-55.8,-54.5,5,2,(0,1,0)))
 body=body.intersect(envelope).clean()
 body=finish_selected(body,lambda b:abs(b.xmin-220)<1e-5 and abs(b.xmax-220)<1e-5 and b.ymin>-43 and b.ymax<-38 and b.zmin>14 and b.zmax<57,.25)
 parts['01-main-chassis']=body
 # Main magnetic cover: front and top only. No projecting camera shelf.
 cover=rr(0,-60,-55,220,-56,93,6,'Y')
 cover=finish(cover,'<Y',.8)
 cover=finish(cover,'>Y',.3)
 # Inset top closure is flush with the side and rear rim, separated by 0.3 mm.
 cover=cover.fuse(box(3.3,-56,90,216.7,-17.8,93))
 # Passive locating lip takes shear; magnets provide normal retention only.
 for x in (18,199.6):cover=cover.fuse(box(x,-56,-35,x+2.4,-50,65))
 cover=cover.fuse(box(20,-56,-51.6,200,-50,-49.6))
 for x,z in mags:cover=cover.cut(cyl(x,-59.15,z,5.2,3.2,(0,1,0)))
 # Ventilate above Pi; roof and side vents have short printable spans.
 for x in range(165,212,6):cover=cover.cut(capsule_z(x+1.25,-48,-24,89.9,94,2.5))
 cover=cover.intersect(envelope)
 cover=finish_selected(cover,lambda b:abs(b.zmin-93)<1e-5 and abs(b.zmax-93)<1e-5 and b.xmin>164 and b.xmax<212 and b.ymin>-49 and b.ymax<-23,.25)
 # Actual approved PH artwork, reused as solid yellow inlays, no logo bridges.
 for i,key in [(10,'F1-yellow-logo'),(11,'F2-yellow-logo')]:
  s=ref(i).translate((26,-20.8,-46.75))
  cover=cover.cut(s);parts[key]=s
 parts['02-magnetic-cover']=cover.clean()
 # Small flush service cap, printed top-face down; two pairs of existing magnets.
 cap=rr(81.3,-10.5,-32.2,138.7,54.7,-28.2,.9)
 cap=finish(cap,'>Z or <Z',.3)
 for x in (101,113):cap=cap.fuse(box(x,-12.6,-31.05,x+6,-9.8,-29.55))
 for x in (88,132):cap=cap.cut(cyl(x,43.5,-32.21,5.2,3.16))
 parts['05-camera-cap']=cap.clean()
 # Existing measured hook profile and M5 fit retained. Fill obsolete top holes.
 for i,x in enumerate(P['clamp_centers']):
  s=ref(17+i).translate((26,0,0))
  for dx in (-7,7):s=s.fuse(cyl(x+dx,44,80.5,2.35,8))
  for z in P['clamp_mount_z']:
   # Restore a complete insert land behind the case, clear of the contact steps.
   s=s.fuse(cyl(x,-14,z,4.5,8.1,(0,1,0)))
   s=s.cut(cyl(x,-14.1,z,2.35,8.2,(0,1,0)))
  # Break the free side-profile edges; central frame-contact lands stay flat.
  s=finish(s,'>X or <X',.6)
  parts[f'03-clamp-{i+1}']=s.clean()
  shoe=ref(19+i).translate((26,0,0))
  for side in ('>Z','<Z'):
   face=cq.Workplane().newObject([shoe]).faces(side).val()
   shoe=cq.Workplane().newObject([shoe]).newObject(face.outerWire().Edges()).chamfer(.6).val()
  parts[f'04-pressure-shoe-{i+1}']=shoe
 # Accurate old hardware models, rigidly repositioned.
 for i in range(8):refs[f'Pi4-{i}']=ref(i).rotate((0,0,0),(0,1,0),180).translate((269,-34.5,170.3))
 for i in (8,9):refs[f'Camera-{i-8}']=ref(i).translate((26,43.5,2.7))
 refs['Battery']=ref(15).translate((-18.5,-68.9,-112.6))
 # Reference belts pass through the rear slots and wrap around both ends of the pack.
 for j,x in enumerate((30,90)):
  outside=poly([(x-5,-13,-18.5),(x-5,-13,65.5),(x-5,-20,65.5),(x-5,-47.7,61.3),(x-5,-47.7,-14.3),(x-5,-20,-18.5)],(10,0,0))
  inside=poly([(x-5.1,-14,-17.5),(x-5.1,-14,64.5),(x-5.1,-20,64.5),(x-5.1,-46.7,60.7),(x-5.1,-46.7,-13.3),(x-5.1,-20,-17.5)],(10.2,0,0))
  strap=outside.cut(inside).fuse(box(x-5,-48.6,15,x+5,-47,31)).clean()
  refs[f'Battery-strap-{j}']=strap
 refs['USB-C-plug-clearance']=box(125,-33,57.3,160,-23,66.3)
 for i in (30,31):refs[f'M5-knob-{i-30}']=ref(i).translate((26,0,0))
 for j,x in enumerate(P['clamp_centers']):refs[f'M5-insert-{j}']=cyl(x,43.5,-22,3.5,10).cut(cyl(x,43.5,-22.1,2.5,10.2))
 for j,i in enumerate(range(32,38)):refs[f'Rubber-pad-{j}']=ref(i).translate((26,0,0))
 for j,(x,z) in enumerate(mags):
  refs[f'Magnet-cover-{j}']=cyl(x,-59.1,z,5,3,(0,1,0))
  refs[f'Magnet-body-{j}']=cyl(x,-55.7,z,5,3,(0,1,0))
 for j,x in enumerate((88,132)):
  refs[f'Magnet-camera-cap-{j}']=cyl(x,43.5,-32.1,5,3)
  refs[f'Magnet-camera-body-{j}']=cyl(x,43.5,-35.3,5,3)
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
 for j,x in enumerate(P['pod_mount_x']):
  refs[f'M3-screw-pod-{j}']=cyl(x,-17.5,-43,1.5,10,(0,1,0)).fuse(cyl(x,-20.5,-43,2.75,3,(0,1,0)))
  refs[f'M3-insert-pod-{j}']=cyl(x,-14,-43,2.5,6,(0,1,0)).cut(cyl(x,-14.1,-43,1.5,6.2,(0,1,0)))
 refs['Frame']=box(-5,0,0,225,59,51).fuse(box(-5,27,51,225,61,78))
 refs['Glass']=box(-5,61,78,225,63,180)
 # Coupon: check magnet clearance/adhesion and the M3 pilot fit.
 coupon=box(0,0,0,66,24,6)
 for x,d in ((11,10.2),(30,10.4),(49,10.6)):coupon=coupon.cut(cyl(x,12,2.85,d/2,3.2))
 coupon=coupon.cut(cyl(60,12,-.1,2.35,6.2))
 export(coupon,OUT/'parts/00-fit-coupon.step');mesh(coupon,OUT/'stl/00-fit-coupon.stl')
 # CAD exports and deterministic print orientations.
 manifest=[];assy=cq.Assembly(name='Attendance-camera-v29-thin-magnetic')
 for name,s in parts.items():
  assert s.isValid() and len(s.Solids())==1,(name,s.isValid(),len(s.Solids()))
  export(s,OUT/'parts'/f'{name}.step');s.exportBrep(str(OUT/'parts'/f'{name}.brep'))
  rot=((1,0,0),-90) if name.startswith('01') else (((1,0,0),90) if name.startswith(('02','F')) else (((0,1,0),90) if name.startswith('03') else (((1,0,0),180) if name.startswith('05') else None)))
  sp=onbed(s,rot);mesh(sp,OUT/'stl'/f'{name}.stl')
  color=cq.Color(1,.8,0) if name.startswith('F') else cq.Color(.18,.19,.20)
  assy.add(s,name=name,color=color)
  manifest.append(dict(name=name,bounds_mm=bounds(s),volume_mm3=s.Volume(),print_bounds_mm=bounds(sp),rotation=rot))
 for name,s in refs.items():
  export(s,REF/f'{name}.step')
  col=cq.Color(.16,.4,.25) if name.startswith(('Pi','Camera-0')) else cq.Color(.5,.5,.52)
  if name in ('Battery',):col=cq.Color(.12,.13,.14)
  if name.startswith('Battery-strap'):col=cq.Color(.29,.30,.31)
  if name.startswith('Rubber-pad'):col=cq.Color(.08,.08,.08)
  if name=='Frame':col=cq.Color(.65,.55,.43)
  if name=='Glass':col=cq.Color(.6,.85,.9,.3)
  assy.add(s,name='REF-'+name,color=col)
 assy.export(str(OUT/'attendance-camera-v29.step'))
 (OUT/'parameters.json').write_text(json.dumps(P,indent=2))
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
 (OUT/'build.json').write_text(json.dumps(dict(cadquery_version=cq.__version__,source_v26_sha256=hashlib.sha256((ROOT/'cad/v26/attendance-camera-v26.step').read_bytes()).hexdigest(),printable_body_count=len(parts),black_piece_count=8,magnet_count=12,additional_M3_screws=2,additional_M3_inserts=2,physical_fit_tested=False),indent=2))
 print(json.dumps(manifest,indent=2),flush=True)
 return parts,refs
if __name__=='__main__':run()
