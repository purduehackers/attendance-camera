"""Deepen only the recessed lens bevel; preserve every fastener surface."""
from pathlib import Path
import sys,json,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v25'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import sketch,mmpt,VI,CUT
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get()
    source=ROOT/'v24/attendance-camera-v24.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - camera block bridging v25'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent;tm=adsk.fusion.TemporaryBRepManager.get()
    cs={o.component.name[:2]:o.component for o in root.occurrences if 'PRINT' in o.component.name}
    original={k:tm.copy(c.bRepBodies.item(0)) for k,c in cs.items()};block=cs['07']
    sk=sketch(block,'v25 recessed 45 degree optical bevel','y',0)
    points=[sk.modelToSketchSpace(mmpt(x,0,z)) for x,z in [(84,-35.1),(99.1,-35.1),(93.5,-29.5),(93.5,-13),(84,-13)]]
    for a,b in zip(points,points[1:]):sk.sketchCurves.sketchLines.addByTwoPoints(a,b)
    axis=sk.sketchCurves.sketchLines.addByTwoPoints(points[-1],points[0])
    inp=block.features.revolveFeatures.createInput(sk.profiles.item(0),axis,CUT)
    inp.setAngleExtent(False,VI('360 deg'));inp.participantBodies=[block.bRepBodies.item(0)]
    block.features.revolveFeatures.add(inp).name='v25 support-free recessed lens bevel'
    hide_sketches(root)
    def diff(a,b):
        q=tm.copy(a);assert tm.booleanOperation(q,tm.copy(b),adsk.fusion.BooleanTypes.DifferenceBooleanType);return q
    def inter(a,b):
        q=tm.copy(a);assert tm.booleanOperation(q,tm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType);return q
    def cyl(x,y,z0,z1,r):return tm.createCylinderOrCone(mmpt(x,y,z0),r/10,mmpt(x,y,z1),r/10)
    current=block.bRepBodies.item(0);checks=[]
    def preserve(name,probe):
        before=inter(original['07'],probe);after=inter(current,probe)
        delta=(diff(before,after).volume+diff(after,before).volume)*1000
        assert delta<1e-5,(name,delta)
        checks.append(dict(region=name,symmetric_difference_mm3=delta))
    for x,y in [(58,0),(84,26),(110,0)]:
        preserve('Complete screw well, seat and shaft hole '+str((x,y)),cyl(x,y,-35,-10,5))
    preserve('19 mm lens throat and opaque collar above bevel',cyl(84,0,-29.5,-13,11.5))
    added=diff(current,original['07']);assert added.volume*1000<1e-5
    removed=diff(original['07'],current)
    outside=diff(removed,cyl(84,0,-35.001,-29.499,15.001));assert outside.volume*1000<1e-5
    # Both designs have the same 30 mm mouth at the exterior z=-35 plane.
    mouth=[]
    for edge in current.edges:
        circle=adsk.core.Circle3D.cast(edge.geometry)
        if circle and abs(circle.center.z*10+35)<1e-5 and abs(circle.center.x*10-84)<1e-5 and abs(circle.center.y*10)<1e-5:
            mouth.append(circle.radius*20)
    assert any(abs(x-30)<1e-5 for x in mouth),mouth
    changes=[]
    for k,c in cs.items():
        assert c.bRepBodies.count==1 and c.bRepBodies.item(0).isSolid
        delta=(c.bRepBodies.item(0).volume-original[k].volume)*1000
        if k!='07':assert abs(delta)<1e-5
        changes.append(dict(part=k,volume_change_mm3=delta))
    assert not [(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    for name in ('insert-sites.json','hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json','clean-top-change.json'):
        data=json.loads((ROOT/'v24'/name).read_text())
        if isinstance(data,dict):
            data['revision']='v25'
            if name=='layout.json':data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['07'])
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    report=dict(source_revision='v24',changed_parts=['07'],protected_regions=checks,component_changes=changes,
        removed_material_mm3=removed.volume*1000,material_added_mm3=added.volume*1000,
        change_confined_to_recessed_lens_bevel=True,external_mouth_diameter_mm=30,lens_throat_diameter_mm=19,
        recessed_bevel_angle_degrees=45,old_recess_depth_mm=1.5,new_recess_depth_mm=5.5,
        all_fastener_surfaces_unchanged=True,all_other_print_components_unchanged=True)
    (OUT/'camera-block-change.json').write_text(json.dumps(report,indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v25-working.f3d')))
    print(json.dumps(report))
