"""Connect hidden camera ledges while preserving exterior and fastener surfaces."""
from pathlib import Path
import json,sys,hashlib,math
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v24'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import box,circles,JOIN,CUT,mmpt,V
from build_simple_v7 import xy_poly
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get();source=ROOT/'v23/attendance-camera-v23.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - hidden support cleanup v24'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent;tm=adsk.fusion.TemporaryBRepManager.get()
    cs={o.component.name[:2]:o.component for o in root.occurrences if 'PRINT' in o.component.name}
    original={k:tm.copy(c.bRepBodies.item(0)) for k,c in cs.items()};cam=cs['04'];block=cs['07']
    # Join the low foot to the carrier plate inside the existing R32 recess.
    # The exposed camera-block surfaces and the 0.2 mm axial clearance stay put.
    xy_poly(cam,'v24 continuous 45 degree hidden foot root',[(53,-5),(59,-11),(59,-6),(55.1,-6),(55.1,-5)],-10,9.3,JOIN)
    # Remove only the shelf corner that overhangs its existing 45-degree root.
    xy_poly(cam,'v24 shelf corner follows existing 45 degree root',[(62.9,1.9),(66.1,5.1),(62.9,5.1)],105.4,8.2,CUT)
    # The 119.6 mm ribbon groove formerly ended with a square 1.7 mm ledge
    # across the print direction. Open a 45-degree runout above the PCB seats.
    xy_poly(cam,'v24 sloped end of long ribbon groove',[(92.9,-9.3),(94.8,-11.2),(92.9,-11.2)],-5.9,119.6,CUT)
    # Extend each hollow screw-well wall down to the solid cavity floor.
    # Restore the exact 8 mm access bore and 3.6 mm shaft clearance afterwards.
    mounts=[(58,0),(84,26),(110,0)]
    circles(block,'v24 continuous hidden screw-well walls',mounts,10,-24,14,JOIN)
    circles(block,'v24 preserve screw driver wells',mounts,8,-35.1,21.9,CUT)
    circles(block,'v24 preserve screw shaft clearance',mounts,3.6,-13.3,3.4,CUT)
    hide_sketches(root)
    assert all(c.bRepBodies.count==1 and c.bRepBodies.item(0).isSolid for c in cs.values())
    health=[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState];assert not health,health
    def difference(a,b):
        q=tm.copy(a);assert tm.booleanOperation(q,tm.copy(b),adsk.fusion.BooleanTypes.DifferenceBooleanType);return q.volume*1000
    def intersect(a,b):
        q=tm.copy(a);assert tm.booleanOperation(q,tm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType);return q
    def cylinder(x,y,z0,z1,r):return tm.createCylinderOrCone(mmpt(x,y,z0),r/10,mmpt(x,y,z1),r/10)
    checks=[]
    def preserve(key,name,probe):
        before=intersect(original[key],probe);after=intersect(cs[key].bRepBodies.item(0),probe)
        delta=difference(before,after)+difference(after,before)
        assert delta<1e-5,(name,delta)
        checks.append(dict(part=key,region=name,symmetric_difference_mm3=delta))
    for x,y in [(58,0),(84,26),(110,0),(69,0),(99,0)]:
        z0,z1=(105.5,113.5) if x in (69,99) else (-10,-2.5)
        preserve('04','M3 insert bore and surrounding seat '+str((x,y)),cylinder(x,y,z0,z1,3.1))
    for x,y in [(73.5,-7.15),(73.5,6.35),(94.5,-7.15),(94.5,6.35)]:
        preserve('04','M2 insert bore and seating face '+str((x,y)),cylinder(x,y,-13.5,-6,3.2))
    for x,y in mounts:
        preserve('07','M3 flat screw seat and shaft hole '+str((x,y)),cylinder(x,y,-13.2,-10,5))
        preserve('07','M3 driver and washer access void '+str((x,y)),cylinder(x,y,-35,-13.2,4))
    preserve('07','Lens collar, aperture and optical flare',cylinder(84,0,-35,-13,16))
    # Protect every exterior point outside the original internal spherical cavity.
    # All additions must lie inside that cavity; no removal anywhere on part 07.
    current=block.bRepBodies.item(0);assert difference(original['07'],current)<1e-5
    added=tm.copy(current);assert tm.booleanOperation(added,tm.copy(original['07']),adsk.fusion.BooleanTypes.DifferenceBooleanType)
    cavity=tm.createSphere(mmpt(84,0,-1),3.12)
    outside=difference(added,cavity);assert outside<1e-5,outside
    checks.append(dict(part='07',region='All exterior surfaces unchanged',symmetric_difference_mm3=outside))
    changes=[]
    for k,c in cs.items():
        delta=(c.bRepBodies.item(0).volume-original[k].volume)*1000
        if k not in ('04','07'):assert abs(delta)<1e-5
        changes.append(dict(part=k,volume_change_mm3=delta))
    for name in ('insert-sites.json','hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json','clean-top-change.json'):
        data=json.loads((ROOT/'v23'/name).read_text())
        if isinstance(data,dict):
            data['revision']='v24'
            if name=='layout.json':data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['04','07'])
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    (OUT/'internal-support-change.json').write_text(json.dumps(dict(source_revision='v23',changed_parts=['04','07'],unchanged_clamp_geometry=True,protected_regions=checks,component_changes=changes),indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v24-working.f3d')))
    print(json.dumps(dict(document=doc.name,health='passed',protected_regions=len(checks),component_changes=changes)))
