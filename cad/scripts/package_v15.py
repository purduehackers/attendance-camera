"""Verify and package nine installed parts; no coupons or reference hardware."""
import argparse, hashlib, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'cad/v15'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path.home() / 'Downloads')
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / 'scripts'))
    from check_artifacts import check_revision
    check_revision('v15')
    report = json.loads((BASE / 'validation.json').read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output / 'attendance-camera-v15-print.zip'
    expected = {}
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for part in report['parts']:
            source = BASE / 'stl' / part['file']
            data = source.read_bytes()
            for i in range(part['quantity']):
                name = source.stem.replace('-print-two', '')
                if part['quantity'] > 1:
                    name += f'-{i+1}'
                name += '.stl'
                assert name not in expected
                bundle.writestr(name, data)
                expected[name] = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(archive) as bundle:
        assert len(bundle.namelist()) == 9
        assert set(bundle.namelist()) == set(expected) and bundle.testzip() is None
        for name, digest in expected.items():
            assert hashlib.sha256(bundle.read(name)).hexdigest() == digest
    notes = args.output / 'attendance-camera-v15-print-notes.txt'
    notes.write_text((BASE / 'PRINT-ADMIN-NOTES.md').read_text().split('\n', 2)[2])
    projects = args.output / 'attendance-camera-v15-H2D-Pro-projects.zip'
    project_files = sorted((BASE/'slicer').glob('*/*.3mf'))
    assert len(project_files) == 7
    with zipfile.ZipFile(projects, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for source in project_files:bundle.write(source,source.name)
        bundle.write(BASE/'PRINT-ADMIN-NOTES.md','READ-BEFORE-PRINTING.md')
    with zipfile.ZipFile(projects) as bundle:
        assert len(bundle.namelist()) == 8 and bundle.testzip() is None
        for source in project_files:
            assert hashlib.sha256(bundle.read(source.name)).hexdigest() == hashlib.sha256(source.read_bytes()).hexdigest()
    print(f'{projects}\n{archive}\n{notes}\nVerified nine installed STL files; physical fit remains untested.')

if __name__ == '__main__':
    main()
