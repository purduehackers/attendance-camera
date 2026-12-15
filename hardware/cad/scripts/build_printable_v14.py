"""Append PETG/0.4 mm manufacturing features to the approved v13 archive.

Clearances are nominal CAD allowances, not a guaranteed H2D Pro accuracy.
Native geometry remains parametric and v13 is left intact.
"""
from pathlib import Path
import json,sys,hashlib,shutil,importlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v14'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_sliding_v13
importlib.reload(build_sliding_v13)
from build_sliding_v13 import (box,circles,ycircles,hexagon,hex_y,camera_hex,
    xz_poly,front_profile,rounded_xz,hide_sketches,mmpt,V,VI,col,JOIN,CUT,
    MOUNTS,PI_HOLES,CAM_HOLES,DOME_MOUNTS)

def face_chamfer(c,name,axis,value,distance):
    faces=[]
    for f in c.bRepBodies.item(0).faces:
        bb=f.boundingBox
        if abs(bb.minPoint.asArray()[axis]*10-value)<1e-5 and abs(bb.maxPoint.asArray()[axis]*10-value)<1e-5:faces.append(f)
    face=max(faces,key=lambda f:f.area)
    edges=[e for loop in face.loops if loop.isOuter for e in loop.edges]
    inp=c.features.chamferFeatures.createInput2()
    inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col(edges),VI(f'{distance} mm'),False)
    feature=c.features.chamferFeatures.add(inp);feature.name=name

def run(_context: str):
    OUT.mkdir(exist_ok=True)
    app=adsk.core.Application.get()
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/'v13/attendance-camera-v13.f3d')))
    doc.activate();doc.name='Doorframe Camera - PETG H2D Pro v14'
    d=adsk.fusion.Design.cast(app.activeProduct);r=d.rootComponent
    cs={o.component.name[:2]:o.component for o in r.occurrences if 'PRINT' in o.component.name}
    refs={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in r.occurrences if o.component.name.startswith(('REFERENCE - INIU','REFERENCE - Raspberry','REFERENCE - Waveshare'))}
    c,p,k,cam,clamp,shoe,dome=[cs[f'{i:02}'] for i in range(1,8)]
    # The face thickens inward. This full-height relief includes the deck and roof
    # so the larger section can pass through its complete upward service path.
    front_profile(p,'v14 front face increased from 2 to 4 mm',.2,-35.05,2.05,JOIN)
    front_profile(c,'v14 0.30 mm outline gap and 4 mm panel travel relief',-.1,-37.1,4.4,CUT)
    box(c,'v14 left rail 0.30 mm clearance',7.3,-35.7,12.5,-33.9,-42.3,232.9,CUT)
    box(c,'v14 right rail 0.30 mm clearance',201.5,-35.7,206.7,-33.9,-42.3,232.9,CUT)
    # Flexible friction contacts: four open-ended, 1.2 mm thick PETG fingers.
    # No hook/detent and no snap fit. Slots have rounded stress-relieving roots.
    for oldz,newz,rootz in ((115,117,110),(165,167,160)):
        box(p,f'v14 remove rigid left land {oldz}',7.1,-35.5,7.6,-34.1,oldz-.1,8.2,CUT)
        box(p,f'v14 remove rigid right land {oldz}',206.4,-35.5,206.9,-34.1,oldz-.1,8.2,CUT)
        rounded_xz(p,f'v14 left flexure rounded slot {rootz}',8.8,rootz,9.8,rootz+18,.49,-35.5,1.4,CUT)
        rounded_xz(p,f'v14 right flexure rounded slot {rootz}',204.2,rootz,205.2,rootz+18,.49,-35.5,1.4,CUT)
        box(p,f'v14 left free tip {rootz}',7,-35.5,9.8,-34.1,rootz+17,1.2,CUT)
        box(p,f'v14 right free tip {rootz}',204.2,-35.5,207,-34.1,rootz+17,1.2,CUT)
        xz_poly(p,f'v14 compliant left friction ramp {newz}',[(7.7,newz),(7.6,newz),(7.2,newz+2),(7.2,newz+6),(7.6,newz+8),(7.7,newz+8)],-35.3,1,JOIN)
        xz_poly(p,f'v14 compliant right friction ramp {newz}',[(206.3,newz),(206.4,newz),(206.8,newz+2),(206.8,newz+6),(206.4,newz+8),(206.3,newz+8)],-35.3,1,JOIN)
    for x in (96,116.5):box(p,'v14 remove rigid camera friction bump '+str(x),x-.01,-11.2,x+1.51,-10.9,4.9,8.2,CUT)
    for x0,x1 in ((99.7,99.81),(114.19,114.3)):
        box(cam,'v14 camera web lateral running clearance '+str(x0),x0,-13.81,x1,-12.39,24.9,75.2,CUT)
    for x0,x1 in ((95.59,99.71),(114.29,118.41)):
        box(cam,'v14 camera flange front running clearance '+str(x0),x0,-12.5,x1,-12.39,24.9,75.2,CUT)
    box(cam,'v14 camera flange rear running clearance',95.99,-11.01,118.01,-10.9,24.9,75.2,CUT)
    box(c,'v14 camera flange 0.30 mm perimeter gap',69.9,-35.1,144.1,35.1,-60.1,2.6,CUT,r=3.3)
    circles(c,'v14 M3 assembly clearance 3.6 mm',MOUNTS,3.6,88.4,2.6,CUT)
    for z in (98.5,156.5):
        ycircles(c,'v14 keeper M3 bore '+str(z),[(14,z)],3.6,20.9,8,CUT)
        hex_y(c,'v14 keeper M3 nut AF6 '+str(z),14,z,6,20.9,5.1)
        ycircles(k,'v14 keeper M3 clearance '+str(z),[(14,z)],3.6,19.1,1.9,CUT)
    circles(cam,'v14 M2 clearance 2.6 mm',CAM_HOLES,2.6,-13.6,9.1,CUT)
    for x,y in CAM_HOLES:camera_hex(cam,'v14 M2 nut AF4.5 depth2 '+str((x,y)),x,y,4.5,-7.9,2)
    for x in (96.5,117.5):box(cam,'v14 M2 nut entry '+str(x),x-2.25,-7.15,x+2.25,1,-7.9,2.3,CUT)
    circles(cam,'v14 dome joint M3 clearance',DOME_MOUNTS,3.6,-10.1,4.2,CUT)
    for x,y in DOME_MOUNTS:hexagon(cam,'v14 dome M3 nut AF6 depth3 '+str((x,y)),x,y,6,-8.9,3)
    circles(cam,'v14 shelf M3 clearance',[(92,-5),(122,-5)],3.6,105.4,8.2,CUT)
    for x in (92,122):hexagon(cam,'v14 shelf M3 nut AF6 '+str(x),x,-5,6,105.4,4.1)
    circles(clamp,'v14 M5 bore 5.8 mm',[(0,43.5)],5.8,-24.1,12.2,CUT)
    hexagon(clamp,'v14 M5 nut AF8.5',0,43.5,8.5,-24.1,4.4)
    circles(clamp,'v14 clamp M3 clearance',[(-7,44),(7,44)],3.6,80.4,8.2,CUT)
    for x in (-7,7):hexagon(clamp,'v14 clamp M3 nut AF6 '+str(x),x,44,6,80.4,4.1)
    circles(dome,'v14 dome M3 clearance',DOME_MOUNTS,3.6,-15.3,5.4,CUT)
    rounded_xz(p,'v14 local camera clearance behind 4 mm face',90,-55,124,-22,4,-34.4,1.5,CUT)
    # Bed-facing perimeter relief keeps first-layer flare out of mating edges.
    face_chamfer(p,'v14 front perimeter 0.3 mm elephant-foot relief',1,-37,.3)
    face_chamfer(dome,'v14 bottom flange 0.3 mm elephant-foot relief',2,-35,.3)
    # Lead-ins on the four locating pins; maintain their 2 mm total projection.
    edges=[]
    for e in c.bRepBodies.item(0).edges:
        circle=adsk.core.Circle3D.cast(e.geometry)
        if circle and abs(circle.radius*10-1.175)<1e-5 and abs(circle.center.y*10-21)<1e-5:edges.append(e)
    assert len(edges)==4,len(edges)
    ci=c.features.chamferFeatures.createInput2();ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col(edges),VI('.2 mm'),False)
    c.features.chamferFeatures.add(ci).name='v14 four locating pin insertion chamfers'
    hide_sketches(r)
    for name,val in [('panel_thickness',4),('slide_clearance_per_face',.3),('friction_finger_preload',.1)]:
        d.userParameters.add('v14_'+name,VI(f'{val} mm'),'mm','Informational: build_printable_v14.py owns geometry')
    checks=[]
    for name,volume in refs.items():
        rc=next(o.component for o in r.occurrences if o.component.name==name);actual=sum(b.volume for b in rc.bRepBodies)
        assert abs(actual-volume)<1e-7,(name,volume,actual)
        checks.append(dict(name=name,bodies=rc.bRepBodies.count,original_volume_cm3=volume,final_volume_cm3=actual))
    (OUT/'reference-preservation.json').write_text(json.dumps(checks,indent=2)+'\n')
    layout=json.loads((ROOT/'v13/layout.json').read_text());layout.update(revision='v14',front_panel_thickness_mm=4,local_panel_camera_relief_thickness_mm=2.6,slide_clearance_per_side_mm=.3,
        camera_slide_clearance_mm=.3,camera_flange_perimeter_clearance_mm=.3,friction_land_interference_mm=.1,
        retention='Captured slides and bottom stop; four compliant PETG friction fingers, no hooks, no top screw',
        friction_finger_section_mm=[1.2,1.2],friction_slot_width_mm=1,friction_slot_root_radius_mm=.49,
        clearance_holes_mm={'M2':2.6,'M3':3.6,'M5':5.8},nut_pocket_across_flats_mm={'M2':4.5,'M3':6,'M5':8.5},
        pi_pin_tip_chamfer_mm=.2,bed_face_perimeter_chamfer_mm=.3,printer_target='Bambu Lab H2D Pro',filament='Generic PETG',nozzle_mm=.4)
    (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    shutil.copy2(ROOT/'v13/camera_verified_dimensions.json',OUT/'camera_verified_dimensions.json')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v14-working.f3d')))
    print(json.dumps({'document':doc.name,'features':d.timeline.count,'out':str(OUT)}))
