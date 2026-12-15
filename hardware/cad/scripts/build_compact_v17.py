"""Native v17: narrow stacked enclosure, rear dovetail lid and flush logo bodies.
All dimensions in mm. Builds a NEW document from preserved v15 reference solids.
M3 pilots are 4.7 mm by explicit user instruction; actual insert OD is unspecified.
"""
from pathlib import Path
import sys,json,math,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'v17'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import component,box,circles,cuts,color,appearance,col,mmpt,V,VI,NEW,JOIN,CUT,sketch,extrude
from build_sliding_v13 import rounded_xz,hide_sketches
from build_simple_v7 import xy_poly,xz_poly
from build_upright_v5 import side_shape,ycircles
from build_clamped_v11 import shift
from build_clamped_v12 import band_profiles
from add_logo_v8 import source_polygons
from build_heatsets_v15 import lead
W=168.; CX=W/2; FRONT=-39.2; BACK=58.4; TOP=190.5; FLOOR=88.5
CLAMPS=(25.,W-25); M3_PILOT=4.7
MOUNTS=[(x+dx,44) for x in CLAMPS for dx in (-7,7)]+[(CX-15,0),(CX+15,0)]
PI_HOLES=[(x,z) for x in (55.5,104.5) for z in (98.5,156.5)]
CAM_HOLES=[(CX+dx,y) for dx in (-10.5,10.5) for y in (-7.15,6.35)]
DOME_MOUNTS=[(CX-26,0),(CX,26),(CX+26,0)]
FRAME=dict(A=51,B=27,C=27,D=34,E=59)

def xcirc(c,name,y,z,diam,x,h,op):
 s=sketch(c,name+' layout','x',x);s.sketchCurves.sketchCircles.addByCenterRadius(s.modelToSketchSpace(mmpt(x,y,z)),diam/20)
 return extrude(c,s,h,op,name)

def rear_profile(c,name,q,y,depth,op):
 # Upper electronics access only: the stepped trim remains below this lid.
 sk=sketch(c,name+' outline','y',y);ln=sk.sketchCurves.sketchLines;ar=sk.sketchCurves.sketchArcs
 def pt(x,z):return sk.modelToSketchSpace(mmpt(x,y,z))
 left=10+q;right=W-10-q;rb=8-q;rt=18-q;bot=92.4+q;zc=100.4
 top_side=172.5+math.sqrt(rt*rt-(8-q)**2);top=TOP-q
 ln.addByTwoPoints(pt(left,zc),pt(left,top_side))
 a=math.atan2(top_side-172.5,left-18);mid=(a+math.pi/2)/2
 ar.addByThreePoints(pt(left,top_side),pt(18+rt*math.cos(mid),172.5+rt*math.sin(mid)),pt(18,top))
 ln.addByTwoPoints(pt(18,top),pt(W-18,top))
 a=math.atan2(top_side-172.5,right-(W-18));mid=(a+math.pi/2)/2
 ar.addByThreePoints(pt(W-18,top),pt(W-18+rt*math.cos(mid),172.5+rt*math.sin(mid)),pt(right,top_side))
 ln.addByTwoPoints(pt(right,top_side),pt(right,zc))
 ar.addByThreePoints(pt(right,zc),pt(W-18+rb/math.sqrt(2),zc-rb/math.sqrt(2)),pt(W-18,bot))
 ln.addByTwoPoints(pt(W-18,bot),pt(18,bot))
 ar.addByThreePoints(pt(18,bot),pt(18-rb/math.sqrt(2),zc-rb/math.sqrt(2)),pt(left,zc))
 return extrude(c,sk,depth,op,name)

def hemi(c,name,r,op):
 sk=sketch(c,name+' section','y',0)
 def pt(x,z):return sk.modelToSketchSpace(mmpt(x,0,z))
 a=pt(CX,-1);b=pt(CX+r,-1);cpt=pt(CX,-1-r)
 sk.sketchCurves.sketchLines.addByTwoPoints(a,b)
 sk.sketchCurves.sketchArcs.addByThreePoints(b,pt(CX+r/math.sqrt(2),-1-r/math.sqrt(2)),cpt)
 ax=sk.sketchCurves.sketchLines.addByTwoPoints(cpt,a)
 inp=c.features.revolveFeatures.createInput(sk.profiles.item(0),ax,op);inp.setAngleExtent(False,VI('360 deg'))
 if op==CUT:inp.participantBodies=[c.bRepBodies.item(0)]
 f=c.features.revolveFeatures.add(inp);f.name=name;sk.isLightBulbOn=False

def flare(c):
 sk=sketch(c,'Optical flare section','y',0)
 pts=[sk.modelToSketchSpace(mmpt(x,0,z)) for x,z in [(CX,-35.1),(CX+15.3666666667,-35.1),(CX+9.5,-33.5),(CX+9.5,-13),(CX,-13)]]
 for a,b in zip(pts,pts[1:]):sk.sketchCurves.sketchLines.addByTwoPoints(a,b)
 ax=sk.sketchCurves.sketchLines.addByTwoPoints(pts[-1],pts[0]);inp=c.features.revolveFeatures.createInput(sk.profiles.item(0),ax,CUT)
 inp.setAngleExtent(False,VI('360 deg'));inp.participantBodies=[c.bRepBodies.item(0)]
 c.features.revolveFeatures.add(inp).name='Recessed lens mouth';sk.isLightBulbOn=False

def trim_rail_top(c,name,radius,y,depth):
 # Clip full-height triangular rails to the same rounded top outline as their host.
 for side in ('left','right'):
  sk=sketch(c,name+' '+side+' outline','y',y)
  def pt(x,z):return sk.modelToSketchSpace(mmpt(x if side=='left' else W-x,y,z))
  pts=[(18-radius,172.5),(-.1,172.5),(-.1,191),(18,191),(18,172.5+radius)]
  for a,b in zip(pts,pts[1:]):sk.sketchCurves.sketchLines.addByTwoPoints(pt(*a),pt(*b))
  sk.sketchCurves.sketchArcs.addByThreePoints(pt(*pts[-1]),pt(18-radius/math.sqrt(2),172.5+radius/math.sqrt(2)),pt(*pts[0]))
  extrude(c,sk,depth,CUT,name+' '+side)

def run(_context: str):
 OUT.mkdir(exist_ok=True);app=adsk.core.Application.get();tm=adsk.fusion.TemporaryBRepManager.get()
 src=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/'v15/attendance-camera-v15.f3d')))
 sd=adsk.fusion.Design.cast(app.activeProduct);saved={}
 for o in sd.rootComponent.occurrences:
  n=o.component.name
  if n.startswith(('REFERENCE - INIU','REFERENCE - Raspberry','REFERENCE - Waveshare','05 ','06 ')) and n not in saved:
   saved[n]=[(b.name,tm.copy(b)) for b in o.component.bRepBodies]
 doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType);doc.name='Doorframe Camera - stacked rear-slide v17'
 d=adsk.fusion.Design.cast(app.activeProduct);d.designType=adsk.fusion.DesignTypes.ParametricDesignType;r=d.rootComponent
 d.unitsManager.distanceDisplayUnits=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
 shell=appearance(d,'Black PETG housing',45,49,53);dark=appearance(d,'Black PETG service parts',43,47,51)
 yellow=appearance(d,'Yellow PETG logo inlays',255,238,0);green=appearance(d,'Reference PCB',27,104,66)
 metal=appearance(d,'Reference steel',155,161,169);gold=appearance(d,'Reference inserts',188,142,52)
 teal=appearance(d,'Reference straps',36,137,143);rubber=appearance(d,'Reference rubber',30,30,30)
 refchecks=[]
 def copy(c,bodies):
  bf=c.features.baseFeatures.add();bf.name='Preserved v15 geometry';bf.startEdit()
  for name,b in bodies:nb=c.bRepBodies.add(b,bf);nb.name=name
  bf.finishEdit()
 for n,bs in saved.items():
  if not n.startswith('REFERENCE'):continue
  m=adsk.core.Matrix3D.create()
  if 'INIU' in n:m.setWithCoordinateSystem(mmpt(20.5,55.8,87.5),V(1,0,0),V(0,0,1),V(0,-1,0))
  elif 'Raspberry' in n:m.setWithCoordinateSystem(mmpt(37,54.4,186),V(0,0,-1),V(1,0,0),V(0,-1,0))
  else:m.setWithCoordinateSystem(mmpt(CX+19,-21.65,-33),V(-1,0,0),V(0,1,0),V(0,0,-1))
  _,c=component(r,n,m);copy(c,bs);color(c,dark if 'INIU' in n else green)
  if 'Raspberry' in n:
   # Original USB-C box was 12.6 mm wide. Official 85 mm-scale drawing outline is ~8.7 mm; use a conservative 9 mm envelope.
   box(c,'Correct oversized USB-C envelope left edge',73.49,63.99,75.3,72.01,46,3.3,CUT)
   box(c,'Correct oversized USB-C envelope right edge',84.3,63.99,86.11,72.01,46,3.3,CUT)
  refchecks.append(dict(name=n,original_volume_cm3=sum(b.volume for _,b in bs),final_volume_cm3=sum(b.volume for b in c.bRepBodies)))
 src.close(False);doc.activate()
 # Integral front, floor and walls; both glass-side planes end at Y58.4.
 _,c=component(r,'01 Integral front housing - PRINT 1')
 rounded_xz(c,'168 mm continuous enclosure',0,-60,W,TOP,18,FRONT,BACK-FRONT)
 rounded_xz(c,'Open electronics and camera cavity',2.4,-57.6,W-2.4,TOP-6,15.6,FRONT+4,BACK-FRONT-6.4,CUT)
 box(c,'Open rear around first measured step',-.1,-.6,W+.1,BACK+.1,-.6,52.2,CUT)
 box(c,'Open rear around upper measured step',-.1,26.4,W+.1,BACK+.1,51.6,27,CUT)
 box(c,'Open lower rear eliminates unsupported internal ceiling',2.4,55.9,W-2.4,BACK+.1,-57.6,57,CUT)
 box(c,'Clear rear band below structural deck',2.4,54.1,W-2.4,BACK+.1,78.6,9.9,CUT)
 box(c,'Deck rooted continuously to front and side walls',2.2,FRONT+3.9,W-2.2,54.1,FLOOR,2.4,JOIN)
 circles(c,'Knob access pockets',[(x,43.5) for x in CLAMPS],52,-60.1,25.6,CUT)
 for x in CLAMPS:box(c,'Rear-open knob access '+str(x),x-26,43.5,x+26,BACK+.1,-60.1,25.6,CUT)
 box(c,'Flush camera block service opening',CX-37.1,-35.1,CX+37.1,BACK+.1,-60.1,2.6,CUT,r=3.3)
 circles(c,'Six M3 clearance holes',MOUNTS,3.6,FLOOR-.1,2.6,CUT)
 side_shape(c,'Self-supporting rear deck lip and lid stop',2.2,[(52.6,88.5),(58.4,88.5),(58.4,92.4),(54.1,92.4),(52.6,90.9)],W-4.4,JOIN)
 # Battery rails run all the way down to the structural deck, no suspended ledges.
 for x in (37.5,124.5):side_shape(c,'45 degree battery rail '+str(x),x,[(20.7,90.9),(24.8,95),(48.8,95),(48.8,90.9)],6,JOIN)
 for x in (23,143):side_shape(c,'45 degree battery low stop '+str(x),x,[(16.8,90.9),(24.8,98.9),(48.8,98.9),(48.8,90.9)],2.8,JOIN)
 for x in (68,102):
  for y in (20,51.7):box(c,'Battery strap slot '+str((x,y)),x,y,x+12,y+2.2,88.4,4.2,CUT)
 # Side-access M3 inserts: through the walls, installed from the OUTSIDE.
 for side in ('left','right'):
  pts=[(2.2,-3),(13.7,8.5),(13.7,17.5),(2.2,17.5)]
  if side=='right':pts=[(W-x,y) for x,y in pts][::-1]
  xy_poly(c,side+' 45 degree tray-mount gusset',pts,122.5,9,JOIN)
  box(c,side+' through-insert receiver',0 if side=='left' else W-13.7,8.5,13.7 if side=='left' else W,17.5,122.5,9,JOIN)
  xcirc(c,side+' M3 through pilot 4.7 mm',13,127,M3_PILOT,-.1 if side=='left' else W-13.8,13.9,CUT)
 # Entire exposed rail is one triangular section; no rectangular stem or tray notches.
 for side in ('left','right'):
  pts=[(0,48.52426406871193),(9.87573593128807,BACK),(0,BACK)]
  if side=='right':pts=[(W-x,y) for x,y in pts][::-1]
  xy_poly(c,side+' continuous triangular 45 degree rail',pts,100.1,90.4,JOIN)
 rear_profile(c,'Rear sliding lid opening and top exit',0,54.1,4.4,CUT)
 for side in ('left','right'):
  pts=[(5.57573593128807,54.1),(9.97573593128807,58.5),(12.5,58.5),(12.5,54.1)]
  if side=='right':pts=[(W-x,y) for x,y in pts][::-1]
  xy_poly(c,side+' complete triangular mating face',pts,100.1,90.5,CUT)
 trim_rail_top(c,'Rails follow rounded roof',18,FRONT-.1,BACK-FRONT+.2)
 for x in (18,144):side_shape(c,'Ramped inward lid stop '+str(x),x,[(47.7,90.9),(53.2,96.4),(54.1,96.4),(54.1,90.9)],6,JOIN)
 box(c,'Top Pi ports and camera screw tool access',50,-8,110,16,184.4,6.2,CUT)
 cuts(c,'Top ventilation',[(x,24,x+3,47) for x in (20,32,128,140)],184.4,6.2)
 cuts(c,'Tether slots through thick roof',[(119,0,124,7),(132,0,137,7)],184.4,6.2)
 # Two plain yellow bodies per mark, filling the recess in a multi-material print.
 logos=[]
 def logo(host,key,width,bottom,y,depth,reverse):
  left=(W-width)/2;scale=width/172
  polys=source_polygons(ROOT/'purdue-hackers-flat-source.svg')
  for i,poly in enumerate(polys):
   pts=[(left+(172-x if reverse else x)*scale,bottom+(166-z)*scale) for x,z in poly]
   if reverse:pts=pts[::-1]
   xz_poly(host,key+' logo filled pocket '+str(i),pts,y,depth,CUT)
   _,lc=component(r,f'{key}{i+1} '+('Glass-side' if reverse else 'Front')+' yellow logo '+str(i+1)+' - PRINT YELLOW 1')
   xz_poly(lc,'Yellow material replacing recessed volume',pts,y,depth,NEW);color(lc,yellow)
   logos.append(lc)
  # Separate point-contact at the official vector's touching corner by 0.4 mm.
  lx=left+(172-57.333 if reverse else 57.333)*scale;lz=bottom+(166-110.667)*scale
  tri=[(lx,lz),(lx+(.4 if reverse else -.4),lz),(lx,lz-.4)]
  xz_poly(host,key+' solid corner relief',tri,y,depth,JOIN)
  xz_poly(logos[-2],key+' matching yellow corner trim',tri,y,depth,CUT)
 logo(c,'F',64,34.366279069767444,FRONT,.8,False)
 color(c,shell)
 _,p=component(r,'02 Glass-side sliding lid - PRINT 1')
 rear_profile(p,'4 mm flat rear lid',.3,BACK,-4,NEW)
 for side in ('left','right'):
  pts=[(10.3,BACK),(10.3,BACK-4),(6.3,BACK-4)]
  if side=='right':pts=[(W-x,y) for x,y in pts][::-1]
  xy_poly(p,side+' matching full-height 45 degree male rail',pts,100.4,89.8,JOIN)
 trim_rail_top(p,'Lid bevel follows rounded roof',17.7,54.3,4.2)
 # The short rear lid uses friction rails without snap hooks; force needs a print check.
 logo(p,'R',80,102.84534883720929,BACK,-.8,True);color(p,dark)
 # Open Pi tray: standard four M2.5 PCB mounting screws, no keeper or pins.
 _,tray=component(r,'03 Removable Pi mounting tray - PRINT 1')
 for i,z in enumerate((98.5,156.5)):
  box(tray,'Pi support crossbar '+str(z),51.5,16.8,108.5,19.2,z-4,8,NEW if i==0 else NEW)
 for x in (51.5,100.5):box(tray,'Pi tray longitudinal spine '+str(x),x,16.8,x+8,19.2,94.5,66,JOIN)
 box(tray,'Left tray mounting arm',14,16.8,55.5,19.2,123,8,JOIN)
 box(tray,'Right tray mounting arm',104.5,16.8,W-14,19.2,123,8,JOIN)
 for side in ('left','right'):
  x=14 if side=='left' else W-16.4
  box(tray,side+' side screw ear on flat tray back',x,8.5,x+2.4,19.2,123,8,JOIN)
  xcirc(tray,side+' M3 clearance',13,127,3.6,x-.1,2.6,CUT)
 ycircles(tray,'Four M2.5 standoffs 8 mm OD',PI_HOLES,8,10,9.2,JOIN)
 ycircles(tray,'M2.5 through pilots 4 mm - load from rear',PI_HOLES,4,9.9,9.4,CUT)
 color(tray,dark)
 # Camera carrier: retain the known board/lens pose, simplify its front panel guide away.
 _,cam=component(r,'04 Camera carrier with through inserts - PRINT 1',shift(z=-25))
 circles(cam,'Camera backplate',[(CX,0)],62,-10,4,NEW)
 box(cam,'Continuous camera spine',CX-29,-11,CX+29,-6,-6,119.5,JOIN)
 box(cam,'Camera attachment shelf',CX-21,-11,CX+21,5,105.5,8,JOIN)
 # Side-down printing: taper shelf extension instead of a horizontal ledge.
 xy_poly(cam,'45 degree shelf root',[(CX-29,-6),(CX-18,5),(CX-15,5),(CX-15,-6)],105.5,8,JOIN)
 circles(cam,'Dome insert bosses',DOME_MOUNTS,10,-10,7.5,JOIN)
 circles(cam,'Dome M3 through pilots 4.7 mm',DOME_MOUNTS,M3_PILOT,-10.1,7.7,CUT)
 circles(cam,'PCB support bosses',CAM_HOLES,6.4,-13.5,7.5,JOIN)
 circles(cam,'M2 through pilots load from rear',CAM_HOLES,3.2,-13.6,7.7,CUT)
 circles(cam,'Front PCB insert tool corridors',[(CX-10.5,-7.15),(CX+10.5,-7.15)],6.4,-6,41,CUT)
 box(cam,'Recessed CSI ribbon groove',CX-9,-11.1,CX+9,-9.4,-6,119.6,CUT)
 xy_poly(cam,'Ribbon lower turn',[(CX-9,-24),(CX+21.5,-24),(CX+9,-11.5),(CX-9,-11.5)],-10.1,4.2,CUT)
 circles(cam,'Carrier shelf M3 through pilots',[(CX-15,0),(CX+15,0)],M3_PILOT,105.4,8.2,CUT)
 box(cam,'Left flat printing face',CX-31.1,-31.1,CX-29,31.1,-10.1,4.2,CUT)
 box(cam,'Right flat printing face',CX+29,-31.1,CX+31.1,31.1,-10.1,4.2,CUT);color(cam,shell)
 # Reuse the measured, filleted C-clamps and moving shoes, updating through bores.
 for key,desc in [('05','Doorframe clamp'),('06','Pressure shoe')]:
  n=next(n for n in saved if n.startswith(key+' '));_,cc=component(r,f'{key} {desc} - PRINT 2',shift(x=CLAMPS[0]));copy(cc,saved[n])
  if key=='05':
   box(cc,'Rear shelf trim clears common glass-side plane',-13.1,55.6,13.1,57.7,80.4,8.2,CUT)
   circles(cc,'M3 full-depth 4.7 mm through bores - underside insert entry',[(-7,44),(7,44)],M3_PILOT,80.4,8.2,CUT)
   circles(cc,'M5 full-depth 6.4 mm through bore',[(0,43.5)],6.4,-24.1,12.2,CUT)
  color(cc,shell if key=='05' else dark);r.occurrences.addExistingComponent(cc,shift(x=CLAMPS[1]))
 # Solid-looking block outside; curved camera cavity remains entirely inside.
 _,block=component(r,'07 Camera block with internal curved cavity - PRINT 1',shift(z=-25))
 box(block,'Continuous rounded camera block',CX-36.8,-34.8,CX+36.8,34.8,-35,34,NEW,r=3)
 box(block,'Full-height filled rear base',CX-36.8,32.4,CX+36.8,BACK,-35,34,JOIN)
 circles(block,'Full-height knob and fingertip clearance',[(x,43.5) for x in CLAMPS],52.6,-35.1,34.2,CUT)
 hemi(block,'Internal spherical camera cavity',31.2,CUT)
 circles(block,'Carrier rim installation space',[(CX,0)],64,-10,9.1,CUT)
 circles(block,'Opaque near-lens collar',[(CX,0)],23,-33,18,JOIN)
 flare(block)
 circles(block,'Camera screw-head clearance',CAM_HOLES,4.4,-17,2.5,CUT)
 circles(block,'Dome screw bosses',DOME_MOUNTS,10,-13.2,3.2,JOIN)
 circles(block,'M3 screw clearance',DOME_MOUNTS,3.6,-13.3,3.4,CUT)
 circles(block,'M3 screw and driver access',DOME_MOUNTS,8,-35.1,21.9,CUT);color(block,shell)
 # Purchased hardware references: M3 outside profile is deliberately unspecified.
 # Seat envelopes show locations only; no claimed knurl interference for M3.
 sites=[]
 def insert(size,owner,center,axis,sgn,length,pilot,od=None,label=''):
  name='REFERENCE - '+label+' '+size+' insert'+(' seat envelope' if od is None else '')
  _,ic=component(r,name);x,y,z=center;fn=circles if axis=='z' else ycircles
  if axis=='x':
   xcirc(ic,name,y,z,od or pilot,x,sgn*length,NEW);xcirc(ic,'Thread bore',y,z,{'M3':3.2}[size],min(x,x+sgn*length)-.01,length+.02,CUT)
  else:
   xy=(x,y) if axis=='z' else (x,z);at=z if axis=='z' else y
   fn(ic,name,[xy],od or pilot,at,sgn*length,NEW)
   fn(ic,'Thread bore',[xy],{'M2':2.2,'M2.5':2.7,'M3':3.2,'M5':5.2}[size],min(at,at+sgn*length)-.01,length+.02,CUT)
  color(ic,gold);sites.append(dict(component=name,size=size,owner=owner,entry_mm=center,axis=axis,direction=sgn,length_mm=length,pilot_mm=pilot,outer_diameter_mm=od))
 for x,z in PI_HOLES:insert('M2.5','03',(x,19.2,z),'y',-1,5.7,4,4.6,'Pi '+str((x,z)))
 for x in CLAMPS:
  for dx in (-7,7):insert('M3','05',(x+dx,44,80.5),'z',1,5.7,M3_PILOT,label='Clamp '+str(x+dx))
  insert('M5','05',(x,43.5,-12),'z',-1,9.5,6.4,7.1,'Clamp adjuster '+str(x))
 for x in (CX-15,CX+15):insert('M3','04',(x,0,80.5),'z',1,5.7,M3_PILOT,label='Carrier shelf '+str(x))
 for x,y in DOME_MOUNTS:insert('M3','04',(x,y,-27.5),'z',-1,5.7,M3_PILOT,label='Camera block '+str((x,y)))
 for x,y in CAM_HOLES:insert('M2','04',(x,y,-31),'z',-1,4,3.2,3.6,'Camera PCB '+str((x,y)))
 for x,sgn in ((0,1),(W,-1)):insert('M3','01',(x,13,127),'x',sgn,5.7,M3_PILOT,label='Pi tray wall '+str(x))
 _,bolts=component(r,'REFERENCE - eleven M3 screws and washers (nine x10, two x16)')
 for x,y in MOUNTS:
  circles(bolts,'M3 washer '+str((x,y)),[(x,y)],7,90.9,.5,NEW);circles(bolts,'M3 head '+str((x,y)),[(x,y)],5.5,91.4,3,JOIN);circles(bolts,'M3 shaft '+str((x,y)),[(x,y)],3,81.4,10,JOIN)
 for x,y in DOME_MOUNTS:
  circles(bolts,'Block M3 washer '+str((x,y)),[(x,y)],7,-38.7,.5,NEW);circles(bolts,'Block M3 head '+str((x,y)),[(x,y)],5.5,-41.7,3,JOIN);circles(bolts,'Block M3 shaft '+str((x,y)),[(x,y)],3,-38.7,10,JOIN)
 for side in ('left','right'):
  x=16.4 if side=='left' else W-16.4;sgn=1 if side=='left' else -1
  xcirc(bolts,side+' tray washer',13,127,7,x,sgn*.5,NEW);xcirc(bolts,side+' tray screw head',13,127,5.5,x+sgn*.5,sgn*3,JOIN);xcirc(bolts,side+' tray screw shaft',13,127,3,x+sgn*.5,-sgn*16,JOIN)
 color(bolts,metal)
 _,pb=component(r,'REFERENCE - four M2.5 x 10 Pi screws')
 for x,z in PI_HOLES:
  ycircles(pb,'Pi M2.5 head '+str((x,z)),[(x,z)],4.5,5.9,2.5,NEW);ycircles(pb,'Pi M2.5 shaft '+str((x,z)),[(x,z)],2.5,8.4,10,JOIN)
 color(pb,metal)
 _,cb=component(r,'REFERENCE - four M2 x 8 camera screws')
 for x,y in CAM_HOLES:
  circles(cb,'Camera M2 head '+str((x,y)),[(x,y)],3.8,-41.7,2,NEW);circles(cb,'Camera M2 shaft '+str((x,y)),[(x,y)],2,-39.7,8,JOIN)
 color(cb,metal)
 _,knobs=component(r,'REFERENCE - purchased M5 x 30 knobs')
 _,pads=component(r,'REFERENCE - six rubber pads')
 for x in CLAMPS:
  circles(knobs,'25 mm knob '+str(x),[(x,43.5)],25,-54.5,18,NEW);circles(knobs,'M5 stud '+str(x),[(x,43.5)],5,-36.5,30,JOIN)
  box(pads,'First ledge pad '+str(x),x-10,9,x+10,19,51,2.5)
  box(pads,'Upper ledge pad '+str(x),x-10,38.5,x+10,48.5,78,2.5)
  box(pads,'Pressure shoe pad '+str(x),x-10,35.5,x+10,51.5,-2.5,2.5,r=2)
 color(knobs,dark);color(pads,rubber)
 route=[(21.1,87.5),(21.1,92),(20.4,95),(20.4,169.5),(52.8,169.5),(52.8,87.5)]
 outer,inner=band_profiles(route,.75)
 for x in (74,108):
  _,s=component(r,'REFERENCE - battery strap '+str(x));side_shape(s,'Strap envelope',x-5,outer,10);side_shape(s,'Strap opening',x-5.1,inner,10.2,CUT)
  box(s,'Top closure overlap',x-5,26,x+5,46,170.25,1.5,JOIN);color(s,teal)
 _,frame=component(r,'REFERENCE - measured frame')
 box(frame,'First ledge',-10,0,W+10,59,0,51);box(frame,'Upper ledge',-10,27,W+10,61,51,27,JOIN)
 color(frame,appearance(d,'Reference frame',158,133,103))
 go,g=component(r,'REFERENCE - glass');box(g,'Glass plane',-10,61,W+10,63,78,142);color(g,appearance(d,'Glass',164,205,221));go.opacity=.18
 hide_sketches(r)
 if d.snapshots.hasPendingSnapshot:d.snapshots.add()
 layout=dict(revision='v17',frame_mm=FRAME,width_mm=W,previous_width_mm=214,width_reduction_percent=round(100*(214-W)/214,2),
  bounds_mm={'x':[0,W],'y':[FRONT,BACK],'z':[-60,TOP]},rear_lid_bounds_z_mm=[92.7,190.2],glass_side_common_plane_y_mm=BACK,
  housing_front_thickness_mm=4,rear_lid_thickness_mm=4,slide_angle_deg=45,slide_normal_clearance_mm=.3,
  stack='Pi in front of battery; battery removed first through rear',battery_bounds_mm={'x':[26.5,141.5],'y':[22.4,51.4],'z':[95,168]},
  pi_mount_centers_xz_mm=PI_HOLES,pi_pcb_back_y_mm=10,pi_pcb_thickness_mm=1.6,pi_usb_c_reference_correction='12.6 to 9.0 mm width; approximate outline measured from official Pi 4 mechanical drawing, not vendor STEP',pi_mount='Four M2.5 x 10 screws, four RX-M2.5x5.7 inserts from tray rear; no pins/keeper',
  camera_mount_centers_xy_mm=CAM_HOLES,camera_block_mounts_xy_mm=DOME_MOUNTS,clamp_centers_x_mm=CLAMPS,
  M3_pilot_mm=M3_PILOT,M3_actual_insert_od_mm=None,M3_note='4.7 mm through holes explicitly requested by user; previous 4.6 mm OD ruthex M3 inserts are not specified for these holes.',
  inserts={'M3':11,'M2.5':4,'M2':4,'M5':2},screws={'M3x10':9,'M3x16':2,'M2.5x10':4,'M2x8':4,'M5x30_knob':2},
  insert_access='Opposite screw side: external sidewalls, underside clamp/shelf, carrier back, Pi tray rear; all pilots through',
  logos='Four separate yellow bodies, flush and co-printed with black host; no empty logo recess bridges',
  rail_side_notches=False,rail_section='continuous triangle to rounded roof',filled_camera_rear_base_height_mm=34,pi_tray_outer_x_mm=[14,154],no_front_removable_lid=True,no_snap_hooks=True,physical_fit_tested=False)
 (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n');(OUT/'insert-sites.json').write_text(json.dumps(sites,indent=2)+'\n')
 (OUT/'reference-preservation.json').write_text(json.dumps(refchecks,indent=2)+'\n')
 d.userParameters.add('v17_M3_through_pilot',VI('4.7 mm'),'mm','User-specified bore; source script owns geometry')
 assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v17-working.f3d')))
 vc=app.activeViewport.camera;vc.cameraType=adsk.core.CameraTypes.OrthographicCameraType;vc.eye=mmpt(350,-300,250);vc.target=mmpt(CX,0,70);vc.upVector=V(0,0,1);vc.isFitView=True;vc.isSmoothTransition=False;app.activeViewport.camera=vc
 app.activeViewport.saveAsImageFile(str(OUT/'first-preview.png'),1400,1200)
 print(json.dumps({'document':doc.name,'features':d.timeline.count,'occurrences':r.occurrences.count,'parts':[(o.component.name,o.component.bRepBodies.count) for o in r.occurrences if 'PRINT' in o.component.name]}))
