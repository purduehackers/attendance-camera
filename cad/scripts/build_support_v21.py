"""Reduce avoidable supports with printable clearance-hole roofs and a flat camera base."""
from pathlib import Path
import json, sys, hashlib, math
import adsk.core, adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v21'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import box, JOIN, CUT
from build_simple_v7 import xy_poly
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True)
    app=adsk.core.Application.get()
    source=ROOT/'v20/attendance-camera-v20.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - lower-support print geometry v21'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
    case=next(o.component for o in root.occurrences if o.component.name.startswith('01 '))
    camera=next(o.component for o in root.occurrences if o.component.name.startswith('04 '))
    before={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in root.occurrences}
    body=camera.bRepBodies.item(0);oldbounds=[list(p.asArray()) for p in (body.boundingBox.minPoint,body.boundingBox.maxPoint)]
    # The full M3 insert boss projects to x=53 while the long spine starts
    # at x=55. Retain the entire boss and extend the spine to the same bed
    # plane. Begin 0.2 mm above the camera block's local z=-1 top surface.
    box(camera,'v21 flat print foot retains full insert wall',53,-11,55.1,-6,-0.8,114.3,JOIN)
    # The six deck bores are screw CLEARANCE holes, not insert pilots. Keep
    # their full 3.6 mm circular clearance and add a 45-degree printable peak.
    for x,y in [(18,44),(32,44),(136,44),(150,44),(69,0),(99,0)]:
        half=1.8/math.sqrt(2)
        xy_poly(case,'v21 self-supporting M3 clearance '+str((x,y)),
                [(x-half-.05,y+half-.05),(x+half+.05,y+half-.05),(x,y+1.8*math.sqrt(2))],88.4,2.6,CUT)
    # Preserve the original tool/port opening, replacing its abrupt 60 mm
    # closing edge with a 45-degree taper in the front-down print direction.
    xy_poly(case,'v21 peaked roof tool-access opening',[(49.9,15.9),(110.1,15.9),(80,46)],184.3,6.4,CUT)
    hide_sketches(root)
    assert camera.bRepBodies.count==1 and body.isSolid
    health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not health,health
    changes=[]
    for o in root.occurrences:
        delta=(sum(b.volume for b in o.component.bRepBodies)-before[o.component.name])*1000
        if o.component==camera:assert delta>0
        elif o.component==case:assert delta<0
        else:assert abs(delta)<1e-5,(o.component.name,delta)
        changes.append(dict(component=o.component.name,volume_change_mm3=delta))
    assert abs(body.boundingBox.minPoint.x*10-53)<1e-5
    for name in ('insert-sites.json','hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json'):
        data=json.loads((ROOT/'v20'/name).read_text())
        if isinstance(data,dict):
            data['revision']='v21'
            if name=='layout.json':data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['01','04'],camera_print_plane_local_x_mm=53)
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    report=dict(source_revision='v20',changed_parts=['01','04'],case_removed_volume_mm3=(before[case.name]-case.bRepBodies.item(0).volume)*1000,added_volume_mm3=(body.volume-before[camera.name])*1000,old_bounds_mm=[[10*x for x in p] for p in oldbounds],new_bounds_mm=[[10*x for x in p.asArray()] for p in (body.boundingBox.minPoint,body.boundingBox.maxPoint)],unchanged_insert_bores_and_mount_centers=True,component_changes=changes)
    (OUT/'print-face-change.json').write_text(json.dumps(report,indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v21-working.f3d')))
    print(json.dumps({k:v for k,v in report.items() if k!='component_changes'}))
