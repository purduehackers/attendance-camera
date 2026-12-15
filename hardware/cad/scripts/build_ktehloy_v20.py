"""Match the v19 mounting bores to the Ktehloy B0CLKDPN65 insert kit.

Run inside Fusion. Import v19 into a new document; never overwrite that source.
Pilot sizes are nominal PETG starting dimensions, not measured printer fits.
"""
from pathlib import Path
import hashlib
import json
import sys
import adsk.core
import adsk.fusion

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'v20'
DOCUMENT = 'Doorframe Camera - Ktehloy insert fit v20'
SOURCE = ROOT / 'v19/attendance-camera-v19.f3d'
PRODUCT = 'https://www.amazon.com/dp/B0CLKDPN65'
SPECS = {
    'M2': dict(outside_diameter_mm=3.2, length_mm=4.0, pilot_mm=2.9, quantity=4),
    'M2.5': dict(outside_diameter_mm=3.5, length_mm=4.0, pilot_mm=3.2, quantity=4),
    'M3': dict(outside_diameter_mm=5.0, length_mm=6.0, pilot_mm=4.7, quantity=11),
    'M5': dict(outside_diameter_mm=7.0, length_mm=10.0, pilot_mm=6.6, quantity=2),
}
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_enclosure import component, circles, color, mmpt, NEW, JOIN, CUT
from build_upright_v5 import ycircles
from build_sliding_v13 import hide_sketches


def run(_context: str):
    OUT.mkdir(exist_ok=True)
    app = adsk.core.Application.get()
    # The initial inspection may already have opened an untouched v19 copy.
    if app.activeDocument.name != DOCUMENT:
        doc = app.importManager.importToNewDocument(
            app.importManager.createFusionArchiveImportOptions(str(SOURCE)))
        doc.name = DOCUMENT
    d = adsk.fusion.Design.cast(app.activeProduct)
    root = d.rootComponent
    assert not any(t.name.startswith('v20 ') for t in d.timeline), 'Use a fresh v19 import'
    sites = json.loads((ROOT / 'v19/insert-sites.json').read_text())
    old_names = {s['component'] for s in sites}
    old_refs = [o for o in root.occurrences if o.component.name in old_names]
    assert len(old_refs) == 21
    gold = old_refs[0].component.bRepBodies.item(0).appearance
    owners = {o.component.name[:2]: o for o in root.occurrences if 'PRINT' in o.component.name}
    before = {k: o.component.bRepBodies.item(0).volume for k, o in owners.items()}
    tray = owners['03'].component
    camera = owners['04'].component
    clamp = owners['05'].component
    pi_points = [(s['entry_mm'][0], s['entry_mm'][2]) for s in sites if s['size'] == 'M2.5']
    # Refill only the existing local bore, then recut it through the whole boss.
    ycircles(tray, 'v20 refill previous Pi insert bores', pi_points, 4.2, 10, 9.2, JOIN)
    ycircles(tray, 'v20 Pi M2.5 through pilots 3.2 mm', pi_points, 3.2, 9.9, 9.4, CUT)
    inverse = owners['04'].transform2.copy()
    assert inverse.invert()
    camera_points = []
    for s in sites:
        if s['size'] == 'M2':
            p = mmpt(*s['entry_mm'])
            p.transformBy(inverse)
            assert abs(p.z * 10 + 6) < 1e-6
            camera_points.append((p.x * 10, p.y * 10))
    circles(camera, 'v20 refill previous camera insert bores', camera_points, 3.4, -13.5, 7.5, JOIN)
    circles(camera, 'v20 camera M2 through pilots 2.9 mm', camera_points, 2.9, -13.6, 7.7, CUT)
    # Both clamps are occurrences of this same component: one feature updates both.
    assert len({o.component.entityToken for o in root.occurrences if o.component.name.startswith('05 ')}) == 1
    circles(clamp, 'v20 clamp M5 through pilot 6.6 mm', [(0, 43.5)], 6.6, -24.1, 12.2, CUT)
    # Replace the reference envelopes with the selected kit dimensions.
    for o in old_refs:
        assert o.deleteMe()
    for s in sites:
        sp = SPECS[s['size']]
        s.update(length_mm=sp['length_mm'], pilot_mm=sp['pilot_mm'],
                 outer_diameter_mm=sp['outside_diameter_mm'], product_url=PRODUCT)
        s['component'] = s['component'].replace(' insert seat envelope', ' insert')
        _, c = component(root, s['component'])
        x, y, z = s['entry_mm']
        fn = ycircles if s['axis'] == 'y' else circles
        centers, start = ([(x, z)], y) if s['axis'] == 'y' else ([(x, y)], z)
        end = start + s['direction'] * s['length_mm']
        fn(c, 'v20 Ktehloy outside envelope', centers, s['outer_diameter_mm'], start, end-start, NEW)
        fn(c, 'v20 nominal thread clearance', centers, float(s['size'][1:]) + .2,
           min(start, end)-.01, abs(end-start)+.02, CUT)
        color(c, gold)
    hide_sketches(root)
    if d.snapshots.hasPendingSnapshot:
        d.snapshots.add()
    # Preserve the glass-side sliding lid in the delivered assembly view.
    for o in root.occurrences:
        if o.component.name.startswith(('02 ', 'R1 ', 'R2 ')):
            o.isLightBulbOn = True
    health = [(t.name, t.errorOrWarningMessage) for t in d.timeline
              if t.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not health, health
    changes = []
    for k, o in owners.items():
        body = o.component.bRepBodies.item(0)
        assert o.component.bRepBodies.count == 1 and body.isSolid
        delta = (body.volume - before[k]) * 1000
        if k not in ('03', '04', '05'):
            assert abs(delta) < 1e-5, (k, delta)
        changes.append(dict(part=k, volume_change_mm3=delta))
    (OUT / 'insert-sites.json').write_text(json.dumps(sites, indent=2)+'\n')
    hardware = json.loads((ROOT / 'v19/hardware.json').read_text())
    hardware.update(revision='v20', insert_product=PRODUCT, insert_brand='Ktehloy',
                    insert_kit='400 pieces M2 M2.5 M3 M4 M5 M6', knobs_already_owned=True)
    hardware['inserts'] = [dict(thread=size, **sp, through=True,
        actual_product=f'Ktehloy {size} x L{sp["length_mm"]:g} x D{sp["outside_diameter_mm"]:g}',
        pilot_basis='Nominal CAD starting fit; physical PETG coupon required')
        for size, sp in SPECS.items()]
    (OUT / 'hardware.json').write_text(json.dumps(hardware, indent=2)+'\n')
    layout = json.loads((ROOT / 'v19/layout.json').read_text())
    layout.update(revision='v20', source_archive_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        M3_actual_insert_od_mm=5.0, M3_note='User-specified 4.7 mm through bore; Ktehloy M3 x L6 x D5 insert',
        pi_mount='Four M2.5 x 10 screws; Ktehloy M2.5 x L4 x D3.5 inserts from PCB-facing side',
        insert_specifications=SPECS, changed_print_parts=['03','04','05'])
    (OUT / 'layout.json').write_text(json.dumps(layout, indent=2)+'\n')
    (OUT / 'bore-change-validation.json').write_text(json.dumps(changes, indent=2)+'\n')
    for filename in ('reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json'):
        data = json.loads((ROOT / 'v19' / filename).read_text())
        if isinstance(data, dict):
            data.update(revision='v20', evidence_note='Inherited v19 check; insert bores only changed in v20')
        (OUT / filename).write_text(json.dumps(data, indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v20-working.f3d')))
    print(json.dumps(dict(document=DOCUMENT, healthy=True, inserts=len(sites), changes=changes)))
