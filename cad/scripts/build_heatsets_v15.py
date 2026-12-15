"""Convert approved v14 nut joints to specified ruthex heat-set inserts.

M3x8 socket screws standardize eleven housing joints; M2x6 fits the 2.2 mm
camera-board holes. M5x30 knobs retain the measured clamp travel. The print
geometry uses the manufacturer's pilot bores; gold references show nominal
installed knurl envelopes, whose intentional interference is audited separately.
"""
from pathlib import Path
import json,sys,shutil,math,importlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v15'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_sliding_v13;importlib.reload(build_sliding_v13)
from build_sliding_v13 import box,circles,ycircles,hide_sketches,MOUNTS,CAM_HOLES,DOME_MOUNTS
from build_enclosure import component,appearance,color,col,VI,NEW,JOIN,CUT
from build_clamped_v11 import shift
INSERTS={'M2':dict(model='RX-M2x4',outer_diameter_mm=3.6,length_mm=4,pilot_mm=3.2,thread_clearance_mm=2.2),
         'M3':dict(model='RX-M3x5.7',outer_diameter_mm=4.6,length_mm=5.7,pilot_mm=4,thread_clearance_mm=3.2),
         'M5':dict(model='RX-M5x9.5',outer_diameter_mm=7.1,length_mm=9.5,pilot_mm=6.4,thread_clearance_mm=5.2)}

def lead(c,name,points,radius):
    edges=[]
    for e in c.bRepBodies.item(0).edges:
        circle=adsk.core.Circle3D.cast(e.geometry)
        if circle and abs(circle.radius*10-radius)<1e-5 and any(math.dist([v*10 for v in circle.center.asArray()],p)<1e-5 for p in points):edges.append(e)
    assert len(edges)==len(points),(name,len(edges),len(points))
    inp=c.features.chamferFeatures.createInput2();inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col(edges),VI('.2 mm'),False)
    c.features.chamferFeatures.add(inp).name=name

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get()
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/'v14/attendance-camera-v14.f3d')))
    doc.activate();doc.name='Doorframe Camera - heat-set inserts v15'
    d=adsk.fusion.Design.cast(app.activeProduct);r=d.rootComponent
    cs={o.component.name[:2]:o.component for o in r.occurrences if 'PRINT' in o.component.name}
    c,cam,clamp,dome=cs['01'],cs['04'],cs['05'],cs['07']
    cam.name='04 Rigid camera carrier with heat-set inserts - PRINT 1'
    refs={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in r.occurrences if o.component.name.startswith(('REFERENCE - INIU','REFERENCE - Raspberry','REFERENCE - Waveshare'))}
    # Replace all loose nuts and outdated screw-length reference bodies.
    for o in list(r.occurrences):
        if o.component.name.startswith(('REFERENCE - two M5 captive','REFERENCE - eleven M3','REFERENCE - four M2')):assert o.deleteMe()
    for z in (98.5,156.5):
        ycircles(c,'v15 restore keeper nut pocket '+str(z),[(14,z)],8,21,8,JOIN)
        ycircles(c,'v15 M3 keeper insert bore 4 x 6.7 '+str(z),[(14,z)],4,21,6.7,CUT)
    lead(c,'v15 M3 keeper insert lead-ins',[(14,21,z) for z in (98.5,156.5)],2)
    # Clamp top shelf: insert installed from the mating face before assembly.
    circles(clamp,'v15 restore M3 clamp nut pockets',[(-7,44),(7,44)],9,80.5,8,JOIN)
    circles(clamp,'v15 clamp M3 pilots 4 x 6.7',[(-7,44),(7,44)],4,88.5,-6.7,CUT)
    lead(clamp,'v15 clamp M3 lead-ins',[(x,44,88.5) for x in (-7,7)],2)
    circles(clamp,'v15 restore lower M5 hex pocket',[(0,43.5)],10.2,-24,12,JOIN)
    circles(clamp,'v15 through clearance for adjustable M5 stud',[(0,43.5)],5.8,-24.1,12.2,CUT)
    circles(clamp,'v15 M5 insert from upper jaw face 6.4 x 10.5',[(0,43.5)],6.4,-12,-10.5,CUT)
    lead(clamp,'v15 M5 insert lead-in',[(0,43.5,-12)],3.2)
    # Carrier shelf follows the same M3 joint stack as the clamp shelves.
    circles(cam,'v15 restore carrier shelf nut pockets',[(92,-5),(122,-5)],9,105.5,8,JOIN)
    circles(cam,'v15 carrier shelf M3 pilots 4 x 6.7',[(92,-5),(122,-5)],4,113.5,-6.7,CUT)
    lead(cam,'v15 carrier shelf M3 lead-ins',[(x,-5,113.5) for x in (92,122)],2)
    # Extend the rear of three bosses to fit the full 5.7 mm M3 insert.
    circles(cam,'v15 full-depth dome insert bosses 9 mm OD',DOME_MOUNTS,9,-10,7.5,JOIN)
    circles(cam,'v15 dome joint M3 pilots 4 x 6.7',DOME_MOUNTS,4,-10,6.7,CUT)
    lead(cam,'v15 dome M3 insert lead-ins',[(x,y,-10) for x,y in DOME_MOUNTS],2)
    # Deeper access seats shorten the grip to 3.2 mm, allowing the same M3x8.
    circles(dome,'v15 dome screw seats recessed 2 mm',DOME_MOUNTS,8,-35.1,21.9,CUT)
    circles(dome,'v15 reinforced 10 mm dome screw bosses',DOME_MOUNTS,10,-13.2,3.2,JOIN)
    circles(dome,'v15 restored M3 dome screw clearance',DOME_MOUNTS,3.6,-13.3,3.4,CUT)
    # Restore all camera nut channels, then install M2 inserts from PCB side.
    for x in (96.5,117.5):box(cam,'v15 close obsolete M2 nut loading channel '+str(x),x-2.25,-7.15,x+2.25,1,-7.9,1.9,JOIN)
    circles(cam,'v15 solid camera insert bosses 6.4 mm OD',CAM_HOLES,6.4,-13.5,7.5,JOIN)
    circles(cam,'v15 M2 camera pilots 3.2 x 5.5',CAM_HOLES,3.2,-13.5,5.5,CUT)
    lead(cam,'v15 camera M2 insert lead-ins',[(x,y,-13.5) for x,y in CAM_HOLES],1.6)
    # Metal references. Socket holes are omitted; body/head envelopes are checked.
    metal=d.appearances.itemByName('Reference connectors');gold=appearance(d,'Reference brass heat-set inserts',188,142,52)
    _,bolts=component(r,'REFERENCE - eleven M3 x 8 socket screws and washers')
    _,cb=component(r,'REFERENCE - four M2 x 6 camera screws',shift(z=-25))
    for x,y in MOUNTS:
        circles(bolts,'M3 washer '+str((x,y)),[(x,y)],7,90.9,.5,NEW)
        circles(bolts,'M3 socket head '+str((x,y)),[(x,y)],5.5,91.4,3,JOIN)
        circles(bolts,'M3 x 8 shaft '+str((x,y)),[(x,y)],3,83.4,8,JOIN)
    for z in (98.5,156.5):
        ycircles(bolts,'Keeper M3 washer '+str(z),[(14,z)],7,18.7,.5,NEW)
        ycircles(bolts,'Keeper M3 socket head '+str(z),[(14,z)],5.5,15.7,3,JOIN)
        ycircles(bolts,'Keeper M3 x 8 shaft '+str(z),[(14,z)],3,18.7,8,JOIN)
    for x,y in DOME_MOUNTS:
        circles(bolts,'Dome M3 washer '+str((x,y)),[(x,y)],7,-38.7,.5,NEW)
        circles(bolts,'Dome M3 socket head '+str((x,y)),[(x,y)],5.5,-41.7,3,JOIN)
        circles(bolts,'Dome M3 x 8 shaft '+str((x,y)),[(x,y)],3,-38.7,8,JOIN)
    for x,y in CAM_HOLES:
        circles(cb,'M2 socket head '+str((x,y)),[(x,y)],3.8,-16.7,2,NEW)
        circles(cb,'M2 x 6 shaft '+str((x,y)),[(x,y)],2,-14.7,6,JOIN)
    color(bolts,metal);color(cb,metal)
    _,ki=component(r,'REFERENCE - keeper heat-set inserts')
    _,cami=component(r,'REFERENCE - camera heat-set inserts',shift(z=-25))
    _,cli=component(r,'REFERENCE - clamp heat-set inserts')
    sites=[]
    def ins(comp,size,label,center,axis,direction,depth,owner,entry_global):
        sp=INSERTS[size];x,y,z=center;length=sp['length_mm']*direction
        if axis=='z':
            f=circles(comp,label+' knurl envelope',[(x,y)],sp['outer_diameter_mm'],z,length,NEW)
            f.bodies.item(0).name=label
            circles(comp,label+' thread clearance',[(x,y)],sp['thread_clearance_mm'],min(z,z+length)-.01,abs(length)+.02,CUT)
        else:
            f=ycircles(comp,label+' knurl envelope',[(x,z)],sp['outer_diameter_mm'],y,length,NEW)
            f.bodies.item(0).name=label
            ycircles(comp,label+' thread clearance',[(x,z)],sp['thread_clearance_mm'],min(y,y+length)-.01,abs(length)+.02,CUT)
        sites.append(dict(label=label,size=size,owner=owner,reference_component=comp.name,entry_global_mm=entry_global,
                          axis=axis,direction=direction,pilot_depth_mm=depth,**sp))
    for z in (98.5,156.5):ins(ki,'M3','Keeper M3 '+str(z),(14,21,z),'y',1,6.7,'01',(14,21,z))
    for x in (92,122):ins(cami,'M3','Carrier shelf M3 '+str(x),(x,-5,113.5),'z',-1,6.7,'04',(x,-5,88.5))
    for x,y in DOME_MOUNTS:ins(cami,'M3','Dome joint M3 '+str((x,y)),(x,y,-10),'z',1,6.7,'04',(x,y,-35))
    for x,y in CAM_HOLES:ins(cami,'M2','Camera PCB M2 '+str((x,y)),(x,y,-13.5),'z',1,5.5,'04',(x,y,-38.5))
    for cx in (25,189):
        for x in (cx-7,cx+7):ins(cli,'M3','Clamp shelf M3 '+str(x),(x,44,88.5),'z',-1,6.7,'05',(x,44,88.5))
        ins(cli,'M5','Clamp adjuster M5 '+str(cx),(cx,43.5,-12),'z',-1,10.5,'05',(cx,43.5,-12))
    for comp in (ki,cami,cli):color(comp,gold)
    assert len(sites)==17
    hide_sketches(r)
    checks=[]
    for name,volume in refs.items():
        rc=next(o.component for o in r.occurrences if o.component.name==name);actual=sum(b.volume for b in rc.bRepBodies)
        assert abs(actual-volume)<1e-7,(name,actual,volume)
        checks.append(dict(name=name,bodies=rc.bRepBodies.count,original_volume_cm3=volume,final_volume_cm3=actual))
    (OUT/'reference-preservation.json').write_text(json.dumps(checks,indent=2)+'\n')
    (OUT/'insert-sites.json').write_text(json.dumps(sites,indent=2)+'\n')
    layout=json.loads((ROOT/'v14/layout.json').read_text());layout.update(revision='v15',
        camera_screws='Four M2 x 6 socket-head screws into RX-M2x4 inserts',
        heat_set_inserts={'M2':4,'M3':11,'M5':2},nut_pocket_across_flats_mm={},
        metal_fasteners={'M5x30_knob':2,'M3x8_socket_screw':11,'M3_washer':11,'M2x6_socket_screw':4},
        insert_specifications=INSERTS,insert_entry_chamfer_mm=.2,dome_screw_grip_thickness_mm=3.2)
    (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    shutil.copy2(ROOT/'v14/camera_verified_dimensions.json',OUT/'camera_verified_dimensions.json')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v15-working.f3d')))
    print(json.dumps({'document':doc.name,'features':d.timeline.count,'heat_set_inserts':len(sites),'out':str(OUT)}))
