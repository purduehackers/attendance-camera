"""Validate and package v20 CAD and unsliced print geometry for Ktehloy inserts."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'cad/v20'
sys.path.insert(0, str(ROOT / 'scripts'))
from check_artifacts import check_mesh


def verify():
    report = json.loads((BASE / 'validation.json').read_text())
    assert report['revision'] == 'v20'
    assert not report['health_warnings'] and not report['interference']
    assert len(report['intentional_insert_contacts']) == 21
    assert report['unique_print_count'] == 11 and report['installed_print_count'] == 13
    assert len(report['motion_checks']) == 12
    assert all(not m['interference'] for m in report['motion_checks'])
    assert report['M3_through_bore_mm'] == 4.7
    assert not report['M3_insert_outside_diameter_unspecified']
    assert report['model_builder_sha256'] == hashlib.sha256((ROOT/'cad/scripts/build_ktehloy_v20.py').read_bytes()).hexdigest()
    layout = json.loads((BASE/'layout.json').read_text())
    assert layout['source_archive_sha256'] == hashlib.sha256((ROOT/'cad/v19/attendance-camera-v19.f3d').read_bytes()).hexdigest()
    checks = json.loads((BASE/'heatset-validation.json').read_text())
    assert len(checks['checks']) == 21 and checks['through_holes']
    for c in checks['checks']:
        assert c['through_bore_interference_mm3'] < 1e-4
        assert c['installation_tip_interference_mm3'] < 1e-4
        assert c['knurl_overlap_mm3'] > 0
    tools = json.loads((BASE/'tool-access-validation.json').read_text())
    assert len(tools) == 29 and all(not t['interference'] for t in tools)
    stacks = json.loads((BASE/'screw-engagement-validation.json').read_text())
    assert len(stacks) == 21
    assert all(s['engagement_mm'] >= float(s['thread'][1:]) for s in stacks)
    # Analytical volume changes include the pre-existing 0.2 mm M5 entry chamfer.
    old_lead = math.pi*.2/3*(3.4**2+3.4*3.2-2*3.2**2)
    remaining_lead = math.pi*.1/3*(3.4**2+3.4*3.3-2*3.3**2)
    changes = json.loads((BASE/'bore-change-validation.json').read_text())
    expected = {'03': math.pi/4*(4**2-3.2**2)*9.2*4,
                '04': math.pi/4*(3.2**2-2.9**2)*7.5*4,
                '05': math.pi/4*(6.4**2-6.6**2)*12 + old_lead - remaining_lead}
    for c in changes:
        assert abs(c['volume_change_mm3']-expected.get(c['part'],0)) < .01, c
    meshes = list((BASE/'stl').glob('*.stl'))
    assert len(meshes) == 11
    for p in meshes:
        check_mesh(p)
    for suffix in ('f3d','step'):
        assert (BASE/f'attendance-camera-v20.{suffix}').stat().st_size > 1000
    return report


def archive(path, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, source in files.items():
            z.write(source, name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and set(z.namelist()) == set(files)
        for name, source in files.items():
            assert hashlib.sha256(z.read(name)).digest() == hashlib.sha256(source.read_bytes()).digest()
    print(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'output/v20')
    args = parser.parse_args()
    verify()
    args.output.mkdir(parents=True, exist_ok=True)
    print_files = {p.name:p for p in (BASE/'multicolor').glob('*.3mf')}
    assert len(print_files) == 2
    for key in ('03','04','05','06','07'):
        p = next((BASE/'stl').glob(key+'-*.stl'))
        count = 2 if key in ('05','06') else 1
        for i in range(count):
            name = p.stem.replace('-print-two','') + (f'-{i+1}' if count==2 else '') + '.stl'
            print_files[name] = p
    assert len(print_files) == 9
    print_files['READ-BEFORE-PRINTING.md'] = BASE/'PRINT-ADMIN-NOTES.md'
    archive(args.output/'attendance-camera-v20-print.zip', print_files)
    project = {f'attendance-camera-v20.{s}':BASE/f'attendance-camera-v20.{s}' for s in ('f3d','step')}
    project.update({p.name:p for p in (BASE/'README.md',BASE/'hardware.json',BASE/'insert-sites.json')})
    archive(args.output/'attendance-camera-v20-project.zip', project)
    files = {str(p.relative_to(BASE)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (BASE/'manifest.json').write_text(json.dumps(dict(revision='v20', files=files,
        native_validation='passed', meshes_validated=True, slicer_validation='not rerun',
        physical_fit_tested=False), indent=2)+'\n')
    print('Native, bore volumes, screw engagement, mesh and archive checks passed.')


if __name__ == '__main__':
    main()
