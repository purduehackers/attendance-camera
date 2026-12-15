"""Build a new native v13 design; preserve all v12 source artifacts.

All geometry inputs are mm. The source constants below own the layout; rebuild
rather than editing the informational Fusion user parameters independently.
"""
from pathlib import Path
import json, math, sys, shutil, hashlib
import adsk.core, adsk.fusion
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'v13'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import component,box,circles,cuts,color,appearance,col,mmpt,V,VI,NEW,JOIN,CUT,sketch,extrude
from build_upright_v5 import side_shape,ycircles
from build_simple_v7 import xy_poly,xz_poly
from build_clamped_v11 import shift,hexagon
from build_clamped_v12 import band_profiles
from reinforce_v9 import fillet_at
from add_logo_v8 import source_polygons

FRAME=dict(A=51,B=27,C=27,D=34,E=59)
FLOOR=88.5; TOP=190.5
MOUNTS=[(cx+dx,44) for cx in (25,189) for dx in (-7,7)]+[(92,-5),(122,-5)]
PI_HOLES=[(x,z) for x in (22.5,71.5) for z in (98.5,156.5)]
CAM_HOLES=[(x,y) for x in (96.5,117.5) for y in (-7.15,6.35)]
DOME_MOUNTS=[(107+26*math.cos(a),26*math.sin(a)) for a in (math.pi/2,7*math.pi/6,11*math.pi/6)]
CLAMP=[(-14,-24),(55,-24),(55,-12),(-4,-12),(-4,53.5),
       (26.5,53.5),(26.5,80.5),(57.6,80.5),(57.6,88.5),(-14,88.5)]

def hex_y(c,name,x,z,af,y,depth,op=CUT):
    rr=af/math.sqrt(3)
    return xz_poly(c,name,[(x+rr*math.cos(i*math.pi/3),z+rr*math.sin(i*math.pi/3)) for i in range(6)],y,depth,op)

def camera_hex(c,name,x,y,af,z,h,op=CUT):
    rr=af/math.sqrt(3)
    return xy_poly(c,name,[(x+rr*math.cos(i*math.pi/3+math.pi/6),y+rr*math.sin(i*math.pi/3+math.pi/6)) for i in range(6)],z,h,op)

def hemisphere(c,name,radius,op):
    sk=sketch(c,name+' section','y',0)
    def pt(x,z):return sk.modelToSketchSpace(mmpt(x,0,z))
    center=pt(107,-1);rim=pt(107+radius,-1);bottom=pt(107,-1-radius)
    sk.sketchCurves.sketchLines.addByTwoPoints(center,rim)
    sk.sketchCurves.sketchArcs.addByThreePoints(rim,pt(107+radius/math.sqrt(2),-1-radius/math.sqrt(2)),bottom)
    axis=sk.sketchCurves.sketchLines.addByTwoPoints(bottom,center)
    inp=c.features.revolveFeatures.createInput(sk.profiles.item(0),axis,op)
    inp.setAngleExtent(False,VI('360 deg'))
    if op==CUT:inp.participantBodies=[c.bRepBodies.item(i) for i in range(c.bRepBodies.count)]
    feature=c.features.revolveFeatures.add(inp);feature.name=name;sk.isLightBulbOn=False
    return feature

def lens_flare(c):
    """19 mm opaque throat opens to 30 mm at the flush bottom face."""
    sk=sketch(c,'Flared optical passage section','y',0)
    points=[(107,-35.1),(122.3666666667,-35.1),(116.5,-33.5),(116.5,-13),(107,-13)]
    lines=sk.sketchCurves.sketchLines
    pts=[sk.modelToSketchSpace(mmpt(x,0,z)) for x,z in points]
    for a,b in zip(pts,pts[1:]):lines.addByTwoPoints(a,b)
    axis=lines.addByTwoPoints(pts[-1],pts[0])
    inp=c.features.revolveFeatures.createInput(sk.profiles.item(0),axis,CUT)
    inp.setAngleExtent(False,VI('360 deg'))
    inp.participantBodies=[c.bRepBodies.item(i) for i in range(c.bRepBodies.count)]
    feature=c.features.revolveFeatures.add(inp);feature.name='Recessed lens flare through service flange';sk.isLightBulbOn=False

def rounded_xz(c,name,x0,z0,x1,z1,radius,y,depth,op=NEW):
    sk=sketch(c,name+' outline','y',y);lines=sk.sketchCurves.sketchLines;arcs=sk.sketchCurves.sketchArcs
    def pt(x,z):return sk.modelToSketchSpace(mmpt(x,y,z))
    rr=radius; q=rr/math.sqrt(2)
    for aa,bb in [((x0+rr,z0),(x1-rr,z0)),((x1,z0+rr),(x1,z1-rr)),((x1-rr,z1),(x0+rr,z1)),((x0,z1-rr),(x0,z0+rr))]:lines.addByTwoPoints(pt(*aa),pt(*bb))
    for aa,mid,bb in [((x1-rr,z0),(x1-rr+q,z0+rr-q),(x1,z0+rr)),((x1,z1-rr),(x1-rr+q,z1-rr+q),(x1-rr,z1)),((x0+rr,z1),(x0+rr-q,z1-rr+q),(x0,z1-rr)),((x0,z0+rr),(x0+rr-q,z0+rr-q),(x0+rr,z0))]:arcs.addByThreePoints(pt(*aa),pt(*mid),pt(*bb))
    return extrude(c,sk,depth,op,name)

def front_profile(c,name,clearance,y,depth,op):
    """Flush service panel with a top feed opening following the body's radius."""
    sk=sketch(c,name+' outline','y',y)
    def pt(x,z):return sk.modelToSketchSpace(mmpt(x,y,z))
    q=clearance;left=10+q;right=204-q;rb=8-q;rt=18-q
    top_side=172.5+math.sqrt(rt**2-(8-q)**2);bottom=-50+q;top=190.5-q
    lines=sk.sketchCurves.sketchLines;arcs=sk.sketchCurves.sketchArcs
    lines.addByTwoPoints(pt(left,-42),pt(left,top_side))
    aa=math.atan2(top_side-172.5,left-18);mid=(aa+math.pi/2)/2
    arcs.addByThreePoints(pt(left,top_side),pt(18+rt*math.cos(mid),172.5+rt*math.sin(mid)),pt(18,top))
    lines.addByTwoPoints(pt(18,top),pt(196,top))
    aa=math.atan2(top_side-172.5,right-196);mid=(aa+math.pi/2)/2
    arcs.addByThreePoints(pt(196,top),pt(196+rt*math.cos(mid),172.5+rt*math.sin(mid)),pt(right,top_side))
    lines.addByTwoPoints(pt(right,top_side),pt(right,-42))
    arcs.addByThreePoints(pt(right,-42),pt(196+rb/math.sqrt(2),-42-rb/math.sqrt(2)),pt(196,bottom))
    lines.addByTwoPoints(pt(196,bottom),pt(18,bottom))
    arcs.addByThreePoints(pt(18,bottom),pt(18-rb/math.sqrt(2),-42-rb/math.sqrt(2)),pt(left,-42))
    return extrude(c,sk,depth,op,name)

def hide_sketches(r):
    for o in r.occurrences:
        for s in o.component.sketches:s.isLightBulbOn=False
        for p in o.component.constructionPlanes:p.isLightBulbOn=False

def run(_context: str):
    OUT.mkdir(exist_ok=True)
    app=adsk.core.Application.get()
    source=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/'v12/doorframe-camera-clamped-v12.f3d')))
    source.activate(); sd=adsk.fusion.Design.cast(app.activeProduct)
    # Copy only measured electronics reference solids into a clean history.
    refs=[]; tm=adsk.fusion.TemporaryBRepManager.get()
    for o in sd.rootComponent.occurrences:
        if o.component.name.startswith(('REFERENCE - INIU','REFERENCE - Raspberry','REFERENCE - Waveshare')):
            refs.append((o.component.name,[(b.name,tm.copy(b)) for b in o.component.bRepBodies]))
    assert len(refs)==3
    doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name='Doorframe Camera - continuous housing v13'
    d=adsk.fusion.Design.cast(app.activeProduct);d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    d.unitsManager.distanceDisplayUnits=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    r=d.rootComponent
    light=appearance(d,'PETG - charcoal shell',45,49,53)
    dark=appearance(d,'PETG - graphite panel',43,47,51)
    green=appearance(d,'Reference PCB green',27,104,66)
    metal=appearance(d,'Reference connectors',155,161,169)
    rubber=appearance(d,'Reference rubber pads',30,30,30)
    teal=appearance(d,'Reference straps teal',36,137,143)
    framecolor=appearance(d,'Measured frame contacts - illustrative rear closure',158,133,103)
    for name,bodies in refs:
        m=adsk.core.Matrix3D.create()
        if 'INIU' in name:m.setWithCoordinateSystem(mmpt(209,22.0,87.5),V(-1,0,0),V(0,0,1),V(0,1,0))
        elif 'Raspberry' in name:m.setWithCoordinateSystem(mmpt(4,67.4,186),V(0,0,-1),V(1,0,0),V(0,-1,0))
        else:m.setWithCoordinateSystem(mmpt(126,-21.65,-33),V(-1,0,0),V(0,1,0),V(0,0,-1))
        o,c=component(r,name,m)
        bf=c.features.baseFeatures.add();bf.name='Unchanged v12 electronics reference geometry';bf.startEdit()
        for bn,b in bodies:
            nb=c.bRepBodies.add(b,bf);nb.name=bn
        bf.finishEdit()
        color(c,dark if 'INIU' in name else green)
        for b in c.bRepBodies:
            if b.name in ('USB3','USB2','Ethernet','USB-C','HDMI0','HDMI1','Audio'):b.appearance=metal
    source.close(False);doc.activate()

    _,c=component(r,'01 Continuous housing with internal mounts - PRINT 1')
    rounded_xz(c,'Continuous structural housing',0,-60,214,TOP,18,-37,97.4)
    rounded_xz(c,'Continuous housing cavity',2.4,-57.6,211.6,TOP-2.4,15.6,-34.6,92.6,CUT)
    front_profile(c,'Flush sliding service opening',0,-37.1,2.6,CUT)
    box(c,'Door clearance below underside',-.1,58.4,214.1,60.5,-60.1,59.5,CUT)
    box(c,'Lower housing rear wall',2.4,56.4,211.6,58.4,-57.6,57,JOIN)
    box(c,'Open rear around first measured step',-.1,-.6,214.1,60.5,-.6,52.2,CUT)
    box(c,'Open rear around upper measured step',-.1,26.4,214.1,60.5,51.6,27,CUT)
    box(c,'Structural electronics and clamp deck',2.4,-34.6,211.6,58,FLOOR,2.4,JOIN)
    circles(c,'52 mm clamp finger-access pockets',[(25,43.5),(189,43.5)],52,-60.1,25.6,CUT)
    for cx in (25,189):box(c,'Open rear of clamp access pocket '+str(cx),cx-26,43.5,cx+26,60.5,-60.1,25.6,CUT)
    box(c,'Flush camera module service opening',70,-35,144,35,-60.1,2.6,CUT,r=3.2)
    circles(c,'Six M3 bench joint clearance holes',MOUNTS,3.4,FLOOR-.1,2.6,CUT)
    # Forward Pi, with ribbed supports: four pins engage 2.75 mm board holes.
    ycircles(c,'Pi supports at 49 x 58 mm pattern',PI_HOLES,6,58,-35,JOIN)
    ycircles(c,'Pi 2.35 mm locating pins',PI_HOLES,2.35,23,-2,JOIN)
    for x,z in PI_HOLES:side_shape(c,'Ribbed Pi support '+str((x,z)),x-3,[(23,z-3),(58,z-3),(58,z+18)],6,JOIN)
    for z in (98.5,156.5):
        side_shape(c,'Keeper support rib '+str(z),11,[(21,z-4),(58,z-4),(58,z+17)],6,JOIN)
        ycircles(c,'Keeper attachment boss '+str(z),[(14,z)],8,58,-37,JOIN)
        ycircles(c,'Keeper M3 clearance '+str(z),[(14,z)],3.4,20.9,8,CUT)
        hex_y(c,'Keeper front-loading captive nut '+str(z),14,z,5.8,20.9,5.1)
    # Battery mass sits near the back wall; cable end faces inward toward the Pi.
    for x in (99,186):box(c,'Battery supporting rail '+str(x),x,28.8,x+6,52.8,90.9,4.1,JOIN)
    box(c,'Battery far end stop',204.5,28.8,207.5,52.8,90.9,8,JOIN)
    box(c,'Battery cable end low stop',84.5,28.8,87.5,52.8,90.9,8,JOIN)
    for x in (129,163):
        for y in (24.0,55.7):box(c,'Full 12 x 2.2 strap slot '+str((x,y)),x,y,x+12,y+2.2,88.4,2.6,CUT)
    # Flush panel captured behind the outer front rim; both guides feed at top.
    box(c,'Left continuous slide rail',5.4,-35.6,10.2,-31.6,-44,224.5,JOIN)
    box(c,'Right continuous slide rail',203.8,-35.6,208.6,-31.6,-44,224.5,JOIN)
    box(c,'Left captured slide groove',7.4,-35.6,12.4,-34,-42.2,232.8,CUT)
    box(c,'Right captured slide groove',201.6,-35.6,206.6,-34,-42.2,232.8,CUT)
    for z in (110,121,132):box(c,'Recessed Pi-side air inlet '+str(z),-.1,-4,2.5,18,z,3,CUT)
    # Roof and floor remain behind slide plane; the long ribbon tongue moves freely.
    box(c,'Covered ribbon entry through floor',95.8,-35.3,118.2,-9.3,88.4,2.6,CUT)
    box(c,'Ribbon tongue exit for full cover removal',95.8,-35.3,118.2,-11.0,188,2.6,CUT)
    box(c,'Top USB and Ethernet service aperture',18,3.5,76.5,24.5,188,2.6,CUT)
    cuts(c,'Top ventilation',[(x,28,x+3,48) for x in (81,93,129,141,153,165,177,189)],188,2.6)
    box(c,'Roof tether bridge',99,1,123,19,184.5,6,JOIN)
    cuts(c,'Accessible roof tether slots',[(102,6,107,13),(115,6,120,13)],184.4,6.2)
    for i,poly in enumerate(source_polygons(ROOT/'purdue-hackers-flat-source.svg')):
        xz_poly(c,'Exterior-facing PH logo recess '+str(i),[(147-x*80/172,100+(166-y)*80/172) for x,y in poly],60.4,-.6,CUT)
    # Official vector pockets meet at a point; separate that corner for a manifold print.
    lx=147-57.333*80/172;lz=100+(166-110.667)*80/172
    xz_poly(c,'Rear logo 0.4 mm manufacturing corner relief',[(lx,lz),(lx+.4,lz),(lx,lz-.4)],60.4,-.6,JOIN)
    color(c,light)

    _,p=component(r,'02 Flush sliding front panel - PRINT 1')
    front_profile(p,'Flush front service panel',.2,-37,2,NEW)
    box(p,'Left captured panel tongue',7.6,-35.4,12.2,-34.2,-42,222.5,JOIN)
    box(p,'Right captured panel tongue',201.8,-35.4,206.4,-34.2,-42,222.5,JOIN)
    box(p,'Camera guide central web',100,-35.1,114,-12.2,-3,91.3,JOIN)
    box(p,'Captured camera guide flange',96,-12.2,118,-11.2,-3,91.3,JOIN)
    for z in (115,165):
        xz_poly(p,'Left tapered friction land '+str(z),[(7.7,z),(7.6,z),(7.35,z+2),(7.35,z+6),(7.6,z+8),(7.7,z+8)],-35.3,1,JOIN)
        xz_poly(p,'Right tapered friction land '+str(z),[(206.3,z),(206.4,z),(206.65,z+2),(206.65,z+6),(206.4,z+8),(206.3,z+8)],-35.3,1,JOIN)
    for x in (96,116.5):side_shape(p,'Camera-guide friction land '+str(x),x,[(-11.3,5),(-11.2,5),(-10.95,7),(-10.95,11),(-11.2,13),(-11.3,13)],1.5,JOIN)
    for i,poly in enumerate(source_polygons(ROOT/'purdue-hackers-flat-source.svg')):
        xz_poly(p,'Official Purdue Hackers recessed mark '+str(i),[(75+x*64/172,34.366279069767444+(166-y)*64/172) for x,y in poly],-37,.6,CUT)
    lx=75+57.333*64/172;lz=34.366279069767444+(166-110.667)*64/172
    xz_poly(p,'Front logo 0.4 mm manufacturing corner relief',[(lx,lz),(lx-.4,lz),(lx,lz-.4)],-37,.6,JOIN)
    color(p,dark)
    yellow=appearance(d,'Optional PH yellow paint',255,238,0)
    for f in p.bRepBodies.item(0).faces:
        bb=f.boundingBox
        if abs(bb.minPoint.y+3.64)<1e-6 and abs(bb.maxPoint.y+3.64)<1e-6 and bb.minPoint.x>=7.5-1e-6 and bb.maxPoint.x<=13.9+1e-6 and bb.minPoint.z>=3.4366-1e-6 and bb.maxPoint.z<=9.6134:f.appearance=yellow

    for f in c.bRepBodies.item(0).faces:
        bb=f.boundingBox
        if abs(bb.minPoint.y-5.98)<1e-6 and abs(bb.maxPoint.y-5.98)<1e-6 and bb.minPoint.x>=6.7-1e-6 and bb.maxPoint.x<=14.7+1e-6 and bb.minPoint.z>=10-1e-6 and bb.maxPoint.z<=17.73:f.appearance=yellow

    _,k=component(r,'03 Screw-free Pi board keeper - PRINT 1')
    box(k,'Keeper spine',11,19.2,17,20.9,94,66)
    for z in (98.5,156.5):
        box(k,'Keeper transverse board restraint '+str(z),11,19.2,75,20.9,z-1.5,2.5,JOIN)
        ycircles(k,'Keeper M3 attachment '+str(z),[(14,z)],3.4,19.1,1.9,CUT)
    color(k,dark)

    # Guard and carrier are now one solid. Camera is installed from below;
    # four M2 metal through-bolts/nuts replace plastic threads and loose clips.
    _,cam=component(r,'04 Rigid camera carrier with captive nuts - PRINT 1',shift(z=-25))
    circles(cam,'Camera backplate',[(107,0)],62,-10,4,NEW)
    box(cam,'Continuous camera spine',78,-11,136,-6,-6,119.5,JOIN)
    box(cam,'Camera attachment shelf',86,-11,128,-.8,105.5,8,JOIN)
    xy_poly(cam,'45 degree shelf print root',[(78,-6),(83.2,-.8),(86,-.8),(86,-6)],105.5,8,JOIN)
    circles(cam,'Three rigid dome joint holes',DOME_MOUNTS,3.4,-10.1,4.2,CUT)
    for x,y in DOME_MOUNTS:hexagon(cam,'Dome joint captive M3 nut '+str((x,y)),x,y,5.8,-8.5,2.6)
    circles(cam,'Camera PCB supports',CAM_HOLES,6.4,-13.5,3.5,JOIN)
    circles(cam,'M2 metal through bolt clearance',CAM_HOLES,2.4,-13.6,9.1,CUT)
    for x,y in CAM_HOLES:camera_hex(cam,'M2 nut recess '+str((x,y)),x,y,4.3,-7.7,1.8)
    for x in (96.5,117.5):box(cam,'Front camera nut loading channel '+str(x),x-2.15,-7.15,x+2.15,1,-7.7,2.1,CUT)
    box(cam,'Recessed CSI ribbon groove',98,-11.1,116,-9.4,-6,119.6,CUT)
    xy_poly(cam,'Ribbon lower turn',[(98,-24),(128.5,-24),(116,-11.5),(98,-11.5)],-10.1,4.2,CUT)
    for x0,x1 in ((93,95.6),(118.4,121)):box(cam,'Ribbon slide outer wall '+str(x0),x0,-13.8,x1,-6,25,75,JOIN)
    for x0,x1 in ((95.6,99.8),(114.2,118.4)):box(cam,'Ribbon slide capture lip '+str(x0),x0,-13.8,x1,-12.4,25,75,JOIN)
    box(cam,'Positive slide bottom stop',95.6,-13.8,118.4,-11,19.4,2.6,JOIN)
    circles(cam,'Camera shelf M3 clearance',[(92,-5),(122,-5)],3.4,105.4,8.2,CUT)
    for x in (92,122):hexagon(cam,'Camera shelf M3 nut '+str(x),x,-5,5.8,105.4,4.1)
    box(cam,'Left flat carrier printing face',75.9,-31.1,78,31.1,-10.1,4.2,CUT)
    box(cam,'Right flat carrier printing face',136,-31.1,138.1,31.1,-10.1,4.2,CUT)
    color(cam,light)

    _,clamp=component(r,'05 Corrected adjustable doorframe clamp - PRINT 2',shift(x=25))
    side_shape(clamp,'A51 B27 C27 D34 E59 clamp profile',-13,CLAMP,26)
    fillet_at(clamp,'4 mm inner roots',[(-4,-12),(-4,53.5)],4,26)
    fillet_at(clamp,'2 mm outside corners',[(-14,-24),(-14,88.5),(55,-24),(55,-12)],2,26)
    side_shape(clamp,'Triangular lower-jaw reinforcement',-13,[(-4,-12),(30,-12),(-4,-4)],26,JOIN)
    circles(clamp,'Purchased M5 stud clearance',[(0,43.5)],5.6,-24.1,12.2,CUT)
    hexagon(clamp,'Captive metal M5 nut',0,43.5,8.3,-24.1,4.4)
    circles(clamp,'Clamp top M3 clearance',[(-7,44),(7,44)],3.4,80.4,8.2,CUT)
    for x in (-7,7):hexagon(clamp,'M3 top shelf captive nut '+str(x),x,44,5.8,80.4,4.1)
    cuts(clamp,'Loose shoe retainer slot',[(-3,29,3,31.5)],-24.1,12.2)
    color(clamp,light);r.occurrences.addExistingComponent(clamp,shift(x=189))
    _,shoe=component(r,'06 Padded moving pressure shoe - PRINT 2',shift(x=25))
    box(shoe,'Pressure spreader',-10,35.5,10,51.5,-8.5,6,r=2)
    box(shoe,'Loose retaining tie tab',-4,31.5,4,37,-8.5,6,JOIN)
    cuts(shoe,'Retaining tie slot',[(-2.5,33,2.5,35)],-8.6,6.2)
    circles(shoe,'Blind seat for metal M5 stud',[(0,43.5)],5.8,-8.6,2.1,CUT)
    color(shoe,dark);r.occurrences.addExistingComponent(shoe,shift(x=189))

    _,dome=component(r,'07 Hemispherical lens housing and flush bottom flange - PRINT 1',shift(z=-25))
    hemisphere(dome,'68 mm hemispherical exterior',34,NEW)
    hemisphere(dome,'2.8 mm hemispherical shell cavity',31.2,CUT)
    circles(dome,'Carrier installation clearance at rim',[(107,0)],64,-10,9.1,CUT)
    circles(dome,'Opaque lens collar hiding PCB',[(107,0)],23,-33,18,JOIN)
    box(dome,'Integral flush bottom service flange',70.2,-34.8,143.8,34.8,-35,2.4,JOIN,r=3)
    lens_flare(dome)
    circles(dome,'Camera screw head clearance in collar',CAM_HOLES,4.4,-17,2.5,CUT)
    circles(dome,'Three integral attachment bosses',DOME_MOUNTS,8,-15.2,5.2,JOIN)
    circles(dome,'M3 through holes in dome bosses',DOME_MOUNTS,3.4,-15.3,5.4,CUT)
    circles(dome,'Recessed screw and tool access',DOME_MOUNTS,8,-35.1,19.9,CUT)
    color(dome,light)

    _,f=component(r,'REFERENCE - A51 B27 C27 D34 E59 contact envelope')
    box(f,'Lower frame contact envelope',-10,0,224,59,0,51)
    box(f,'Upper step contact envelope',-10,27,224,61,51,27,JOIN)
    color(f,framecolor)
    glass_o,glass=component(r,'REFERENCE - glass behind case - thickness illustrative')
    box(glass,'Glass surface at measured upper boundary',-10,61,224,63,78,142)
    color(glass,appearance(d,'Reference glass',164,205,221));glass_o.opacity=.18
    _,pads=component(r,'REFERENCE - six 3 mm rubber pads shown compressed to 2.5')
    for cx in (25,189):
        box(pads,'First ledge pad '+str(cx),cx-10,9,cx+10,19,51,2.5)
        box(pads,'Upper ledge pad '+str(cx),cx-10,38.5,cx+10,48.5,78,2.5)
        box(pads,'Pressure shoe pad '+str(cx),cx-10,35.5,cx+10,51.5,-2.5,2.5,r=2)
    color(pads,rubber)
    _,knobs=component(r,'REFERENCE - purchased M5 x 30 star knobs - conservative head envelope')
    _,nuts=component(r,'REFERENCE - two M5 captive metal nuts')
    for cx in (25,189):
        circles(knobs,'Purchased 25 mm knob envelope '+str(cx),[(cx,43.5)],25,-54.5,18,NEW)
        circles(knobs,'M5 x 30 metal stud '+str(cx),[(cx,43.5)],5,-36.5,30,JOIN)
        hexagon(nuts,'M5 metal nut '+str(cx),cx,43.5,8,-23.7,4,NEW)
        circles(nuts,'M5 thread envelope clearance '+str(cx),[(cx,43.5)],5.2,-23.8,4.2,CUT)
    color(knobs,dark);color(nuts,metal)
    _,bolts=component(r,'REFERENCE - eleven M3 x 10 screws and washers')
    _,mn=component(r,'REFERENCE - eleven M3 captive nuts')
    for x,y in MOUNTS:
        circles(bolts,'M3 washer '+str((x,y)),[(x,y)],7,90.9,.5,NEW)
        circles(bolts,'M3 button head '+str((x,y)),[(x,y)],5.7,91.4,1.65,JOIN)
        circles(bolts,'M3 x 10 shaft '+str((x,y)),[(x,y)],3,81.4,10,JOIN)
        hexagon(mn,'M3 nut '+str((x,y)),x,y,5.5,82.1,2.4,NEW)
        circles(mn,'Thread clearance '+str((x,y)),[(x,y)],3.2,82,2.6,CUT)
    for z in (98.5,156.5):
        ycircles(bolts,'Keeper washer '+str(z),[(14,z)],7,18.7,.5,NEW)
        ycircles(bolts,'Keeper screw head '+str(z),[(14,z)],5.7,17.05,1.65,JOIN)
        ycircles(bolts,'Keeper screw shaft '+str(z),[(14,z)],3,18.7,10,JOIN)
        hex_y(mn,'Keeper nut '+str(z),14,z,5.5,23.5,2.4,NEW)
        ycircles(mn,'Keeper thread clearance '+str(z),[(14,z)],3.2,23.4,2.6,CUT)
    for x,y in DOME_MOUNTS:
        circles(bolts,'Dome screw washer '+str((x,y)),[(x,y)],7,-40.7,.5,NEW)
        circles(bolts,'Dome button head '+str((x,y)),[(x,y)],5.7,-42.35,1.65,JOIN)
        circles(bolts,'Dome M3 x 10 shaft '+str((x,y)),[(x,y)],3,-40.7,10,JOIN)
        hexagon(mn,'Dome M3 nut '+str((x,y)),x,y,5.5,-33.4,2.4,NEW)
        circles(mn,'Dome nut thread clearance '+str((x,y)),[(x,y)],3.2,-33.5,2.6,CUT)
    color(bolts,metal);color(mn,metal)
    _,cb=component(r,'REFERENCE - four M2 x 10 camera bolts and nuts',shift(z=-25))
    for x,y in CAM_HOLES:
        circles(cb,'M2 head '+str((x,y)),[(x,y)],3.8,-16.2,1.5,NEW)
        circles(cb,'M2 x 10 shaft '+str((x,y)),[(x,y)],2,-14.7,10,JOIN)
        camera_hex(cb,'M2 nut '+str((x,y)),x,y,4,-7.6,1.6,NEW)
        circles(cb,'M2 nut thread envelope '+str((x,y)),[(x,y)],2.2,-7.7,1.8,CUT)
    color(cb,metal)
    route=[(25.1,87.5),(25.1,92),(24.4,95),(24.4,169.5),(56.8,169.5),(56.8,87.5)]
    exterior,interior=band_profiles(route,.75)
    for x in (135,169):
        _,s=component(r,'REFERENCE - 10 mm battery strap at X'+str(x))
        side_shape(s,'Strap envelope',x-5,exterior,10)
        side_shape(s,'Strap opening',x-5.1,interior,10.2,CUT)
        box(s,'Closure overlap',x-5,22.15,x+5,23.65,120,30,JOIN)
        color(s,teal)
    hide_sketches(r)
    if d.snapshots.hasPendingSnapshot:d.snapshots.add()
    for o in r.occurrences:
        if 'PRINT' in o.component.name:assert o.component.bRepBodies.count==1 and o.component.bRepBodies.item(0).isSolid,(o.name,o.component.bRepBodies.count)
    reference_checks=[]
    for name,bodies in refs:
        current=next(o.component for o in r.occurrences if o.component.name==name)
        expected=sum(b.volume for _,b in bodies);actual=sum(b.volume for b in current.bRepBodies)
        assert current.bRepBodies.count==len(bodies) and abs(actual-expected)<1e-7,(name,actual,expected)
        reference_checks.append({'name':name,'bodies':len(bodies),'original_volume_cm3':expected,'final_volume_cm3':actual})
    (OUT/'reference-preservation.json').write_text(json.dumps(reference_checks,indent=2)+'\n')
    for name,val in FRAME.items():d.userParameters.add('v13_frame_'+name,VI(f'{val} mm'),'mm','Approved measured contact profile; edit source constants and rebuild')
    for name,val in [('slide_side_clearance',.2),('pi_pin_diameter',2.35),('battery_lead_length',185)]:d.userParameters.add('v13_'+name,VI(f'{val} mm'),'mm','Design source: build_sliding_v13.py')
    layout={'revision':'v13','frame_mm':FRAME,'frame_vertical_total_mm':78,'frame_horizontal_total_mm':61,'underside_boundary_mm':59,
            'frame_rear_transition_is_illustrative':True,'case_floor_z_mm':88.5,'case_outer_xyz_mm':[214,97.4,250.5],'internal_deck_z_mm':88.5,
            'clamp_shape_yz_mm':CLAMP,'clamp_centers_x_mm':[25,189],'clamp_screw_axis_y_mm':43.5,'knob_access_width_mm':52,'knob_radial_clearance_mm':13.5,'knob_access_top_z_mm':-34.5,'knob_access_rear_is_open':True,'bench_mount_centers_xy_mm':MOUNTS,
            'pi_mount_pattern_xz_mm':PI_HOLES,'pi_pin_diameter_mm':2.35,'pi_keeper_gap_mm':.5,'slide_clearance_per_side_mm':.2,
            'battery_bounds_mm':{'x':[88,203],'y':[26.4,55.4],'z':[95,168]},'battery_cable_end':'Left, facing Pi internally','supplied_lead_length_mm':185,
            'strap_centers_x_mm':[135,169],'strap_route_yz_mm':route,'strap_width_mm':10,'strap_envelope_thickness_mm':1.5,
            'camera_screws':'Four M2 x 10 with metal nuts; no plastic threads','camera_mount_pattern_xy_mm':CAM_HOLES,
            'lens_tip_z_mm':-57.7,'dome_throat_z_mm':-58.5,'bottom_service_flange_z_mm':-60,'flared_lens_mouth_diameter_mm':30,'dome_radius_mm':34,'dome_wall_mm':2.8,'dome_aperture_mm':19,'dome_mounts_xy_mm':DOME_MOUNTS,'camera_lens_extent_is_assumed':True,
            'metal_fasteners':{'M5x30_knob':2,'M5_nut':2,'M3x10':11,'M3_nut':11,'M3_washer':11,'M2x10':4,'M2_nut':4},
            'design_reference':'Flock-style rounded charcoal body, clean front fascia, integrated optical pod; original PH branding',
            'retention':'Captured side and camera slides, bottom stop, six tapered friction lands; no top tab or screw',
            'friction_land_interference_mm':.05,'battery_shift_rearward_mm':34.8,'pi_shift_forward_mm':30,
            'structural_housing_bounds_mm':{'x':[0,214],'y':[-37,60.4],'z':[-60,190.5]},'front_logo_center_xz_mm':[107,65.25],'camera_lowered_mm':25,
            'front_logo_width_mm':64,'rear_logo_width_mm':80,'logo_corner_relief_mm':.4,'rear_logo_reads_from_outside_glass':True,
            'printed_snaps':0,'printed_threads':0,'coupon_files':[],'physical_fit_tested':False}
    (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    shutil.copy2(ROOT/'v12/camera_verified_dimensions.json',OUT/'camera_verified_dimensions.json')
    ex=d.exportManager;assert ex.execute(ex.createFusionArchiveExportOptions(str(OUT/'v13-working.f3d')))
    cam=app.activeViewport.camera;cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
    cam.eye=mmpt(400,-280,250);cam.target=mmpt(107,0,80);cam.upVector=V(0,0,1);cam.isFitView=True;cam.isSmoothTransition=False
    app.activeViewport.camera=cam;app.activeViewport.saveAsImageFile(str(OUT/'first-preview.png'),1600,1200)
    print(json.dumps({'document':doc.name,'print_occurrences':sum('PRINT' in o.component.name for o in r.occurrences),'out':str(OUT)}))
