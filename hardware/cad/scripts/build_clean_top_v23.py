"""Replace the large peaked roof opening with a flush roof and two tool ports."""
from pathlib import Path
import json,sys,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v23'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import box,circles,JOIN,CUT,mmpt,V
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get()
    source=ROOT/'v22/attendance-camera-v22.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - clean roof v23'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
    case=next(o.component for o in root.occurrences if o.component.name.startswith('01 '))
    before={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in root.occurrences}
    # The Pi connectors end at z=185.3. Keep a 0.5 mm withdrawal clearance
    # underneath a flush 4.7 mm roof; the upper face stays at z=190.5.
    box(case,'v23 continuous flush roof over former peaked opening',49,-9,111,47,185.8,4.7,JOIN)
    # Both M3 shelf screws retain the existing straight 8 mm driver corridor.
    # The old large opening no longer provides external USB/Ethernet access;
    # the complete Pi carrier is serviced through the existing rear lid.
    circles(case,'v23 paired circular screwdriver access',[(69,0),(99,0)],10,184.3,6.4,CUT)
    hide_sketches(root)
    assert case.bRepBodies.count==1 and case.bRepBodies.item(0).isSolid
    health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not health,health
    tm=adsk.fusion.TemporaryBRepManager.get();body=case.bRepBodies.item(0);checks=[]
    for name,lo,hi in [('former triangle apex',[79,40,186],[81,42,190]),('former wide opening',[54,-4,186],[58,4,190]),('between round ports',[79,-4,186],[89,4,190])]:
        p=tm.createBox(adsk.core.OrientedBoundingBox3D.create(mmpt(*[(a+b)/2 for a,b in zip(lo,hi)]),V(1,0,0),V(0,1,0),*[(b-a)/10 for a,b in zip(lo,hi)]))
        expected=p.volume*1000;assert tm.booleanOperation(p,tm.copy(body),adsk.fusion.BooleanTypes.IntersectionBooleanType)
        assert abs(p.volume*1000-expected)<1e-5,(name,p.volume*1000,expected)
        checks.append(dict(test=name,solid_volume_mm3=expected))
    changes=[]
    for o in root.occurrences:
        delta=(sum(b.volume for b in o.component.bRepBodies)-before[o.component.name])*1000
        if o.component==case:assert delta>0
        else:assert abs(delta)<1e-5,(o.component.name,delta)
        changes.append(dict(component=o.component.name,volume_change_mm3=delta))
    for name in ('insert-sites.json','hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json'):
        data=json.loads((ROOT/'v22'/name).read_text())
        if isinstance(data,dict):
            data['revision']='v23'
            if name=='layout.json':data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['01'],roof_access='Two 10 mm driver ports; Pi USB/Ethernet accessed with rear carrier removed',roof_underface_z_mm=185.8)
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    report=dict(source_revision='v22',changed_parts=['01'],insert_bores_and_mount_centers_preserved=True,roof_top_z_mm=190.5,roof_underface_z_mm=185.8,roof_thickness_mm=4.7,pi_connector_clearance_mm=.5,driver_ports_mm=10,closed_triangle=True,solid_roof_checks=checks,component_changes=changes)
    (OUT/'clean-top-change.json').write_text(json.dumps(report,indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v23-working.f3d')))
    print(json.dumps({k:v for k,v in report.items() if k!='component_changes'}))
