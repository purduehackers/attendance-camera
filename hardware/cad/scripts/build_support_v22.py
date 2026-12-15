"""Simplify camera-carrier overhangs while preserving its fasteners and tool paths."""
from pathlib import Path
import json,sys,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v22'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import box,JOIN,CUT
from build_simple_v7 import xy_poly,xz_poly
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get();source=ROOT/'v21/attendance-camera-v21.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - printable camera carrier v22'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
    cam=next(o.component for o in root.occurrences if o.component.name.startswith('04 '))
    before={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in root.occurrences}
    # Give the lowest M3 boss a real flat, retaining the complete 4.7 mm bore.
    # This stays inside the existing 32 mm carrier-rim recess in the camera block.
    box(cam,'v22 flat foot on lowest camera boss',53,-5,55.6,5,-10,7.5,JOIN)
    # Retain all three M3 bosses; remove only unsupported blank rim corners.
    xy_poly(cam,'v22 lower rim 45 degree left slope',[(52.8,-32.2),(80.2,-32.2),(53,-5),(52.8,-5)],-10.1,7.8,CUT)
    xy_poly(cam,'v22 lower rim 45 degree right slope',[(52.8,5),(53,5),(80.2,32.2),(52.8,32.2)],-10.1,7.8,CUT)
    # The PCB seating plane remains z=-13.5. Add roots below each projecting boss.
    for x,y in [(73.5,-7.15),(73.5,6.35),(94.5,-7.15),(94.5,6.35)]:
        xz_poly(cam,'v22 45 degree PCB boss root '+str((x,y)),
                [(x-6.7,-9.9),(x-3.1,-13.5),(x-3.1,-9.9)],y-3.2,6.4,JOIN)
    # Support the two raised rear M3 bosses with roots expanding at 45 degrees
    # in both transverse directions. Stay inside the 32 mm rim recess.
    for x,y in [(84,26),(110,0)]:
        xy_poly(cam,'v22 tapered rear M3 boss root '+str((x,y)),
                [(x-8.6,y-1.4),(x-4.7,y-5),(x-4.7,y+5),(x-8.6,y+1.4)],-6.1,3.6,JOIN)
        xz_poly(cam,'v22 45 degree rear M3 root top '+str((x,y)),
                [(x-8.6,-6),(x-8.6,-2.4),(x-4.7,-2.4),(x-4.7,-2.5)],y-5.1,10.2,CUT)
    # Open the two tool grooves with an ascending roof toward the open front.
    # The entire original 6.4 mm cylinder remains accessible; no 41 mm bridge roof.
    for x in (73.5,94.5):
        xy_poly(cam,'v22 open 45 degree heat-set tool channel '+str(x),
                [(x-3.2,-10.35),(x+3.2,-10.35),(x+7.65,-5.9),(x-3.2,-5.9)],-6,41.1,CUT)
    hide_sketches(root)
    health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not health,health
    assert cam.bRepBodies.count==1 and cam.bRepBodies.item(0).isSolid
    changes=[]
    for o in root.occurrences:
        delta=(sum(b.volume for b in o.component.bRepBodies)-before[o.component.name])*1000
        if o.component!=cam:assert abs(delta)<1e-5,(o.component.name,delta)
        changes.append(dict(component=o.component.name,volume_change_mm3=delta))
    for name in ('insert-sites.json','hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json'):
        data=json.loads((ROOT/'v21'/name).read_text())
        if isinstance(data,dict):
            data['revision']='v22'
            if name=='layout.json':data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['04'])
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    (OUT/'support-geometry-change.json').write_text(json.dumps(dict(source_revision='v21',changed_parts=['04'],insert_bores_and_mount_centers_preserved=True,component_changes=changes),indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v22-working.f3d')))
    print(json.dumps(dict(document=doc.name,healthy=True,changed_parts=['04'],camera_volume_change_mm3=(cam.bRepBodies.item(0).volume-before[cam.name])*1000)))
