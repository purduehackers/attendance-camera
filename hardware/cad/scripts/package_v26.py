"""Verify current native/mesh/slicer evidence and package by destination printer."""
from pathlib import Path
import json,hashlib,zipfile,sys
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v26';OUT=ROOT/'output/v26'
sys.path.insert(0,str(ROOT/'scripts'))
from check_artifacts import check_mesh
def archive(path,files):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,source in files.items():z.write(source,name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and set(z.namelist())==set(files)
        for name,source in files.items():assert hashlib.sha256(z.read(name)).digest()==hashlib.sha256(source.read_bytes()).digest()
    print(path)
def main():
    native=json.loads((BASE/'validation.json').read_text())
    assert not native['health_warnings'] and not native['interference']
    assert len(native['intentional_insert_contacts'])==23
    assert len(native['motion_checks'])==13 and all(not m['interference'] for m in native['motion_checks'])
    assert native['model_builder_sha256']==hashlib.sha256((ROOT/'cad/scripts/build_split_v26.py').read_bytes()).hexdigest()
    change=json.loads((BASE/'split-carrier-change.json').read_text())
    assert len(change['protected_regions'])==9 and all(c['symmetric_difference_mm3']<1e-5 for c in change['protected_regions'])
    assert change['old_diagonal_support_roots_removed']
    holes=json.loads((BASE/'heatset-validation.json').read_text())
    assert len(holes['checks'])==23 and all(h['through_bore_interference_mm3']<1e-4 and h['installation_tip_interference_mm3']<1e-4 for h in holes['checks'])
    tools=json.loads((BASE/'tool-access-validation.json').read_text());assert len(tools)==33 and all(not t['interference'] for t in tools)
    meshes=list((BASE/'stl').glob('*.stl'));assert len(meshes)==12
    for p in meshes:
        check_mesh(p)
        if not p.name.startswith(('04A-','04B-')):assert p.read_bytes()[80:]==(ROOT/'cad/v25/stl'/p.name).read_bytes()[80:],p
    sliced=json.loads((BASE/'slicer-validation.json').read_text());assert len(sliced['parts'])==8
    assert len(json.loads((BASE/'slicer-geometry-validation.json').read_text()))==8
    for p in sliced['parts']:
        path=BASE/p['project'];assert p['project_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        assert p['slicer_return_code']==0 and not p['warning_message'] and p['fits_configured_bed']
        with zipfile.ZipFile(path) as z:s=json.loads(z.read('Metadata/project_settings.config'))
        assert s['enable_support']=='1' and s['support_critical_regions_only']=='0'
        if p['part_id'] not in ('01','02'):
            assert s['printer_model']=='Bambu Lab A1 mini' and s['nozzle_diameter']==['0.4']
            assert s['filament_max_volumetric_speed']==['13'] and s['nozzle_temperature']==['245']
        else:assert path.read_bytes()==next((ROOT/'cad/v25/slicer'/p['part_id']).glob('*.3mf')).read_bytes()
    for key in ('03','04A','04B','05'):
        gaps=json.loads((BASE/'slicer'/key/'bridge-gap-review.json').read_text())
        assert max(g['gap_mm'] for g in gaps['longest_gaps'])<2.5
    bridge=json.loads((BASE/'slicer/07/counterbore-bridge-review.json').read_text())
    assert bridge['source_mesh_matches'] and bridge['support_extrusion_cm3']==0 and bridge['max_gap_mm']<7.1
    assert all(not h['intrusion'] and h['minimum_toolpath_clear_diameter_mm']>3.5 for h in bridge['screw_holes'])
    assert next(p['support_extrusion_cm3'] for p in sliced['parts'] if p['part_id']=='07')==0
    OUT.mkdir(parents=True,exist_ok=True)
    notes={'READ-BEFORE-PRINTING.md':BASE/'PRINT-ADMIN-NOTES.md'}
    a1={};h2d={}
    for p in sliced['parts']:
        path=BASE/p['project'];(h2d if p['part_id'] in ('01','02') else a1)[path.name]=path
    assert len(a1)==6 and len(h2d)==2
    archive(OUT/'attendance-camera-v26-A1-Mini.zip',dict(a1,**notes))
    archive(OUT/'attendance-camera-v26-H2D-Pro.zip',dict(h2d,**notes))
    prints={p.name:p for p in (BASE/'multicolor').glob('*.3mf')}
    for key in ('03','04A','04B','05','06','07'):
        path=next((BASE/'stl').glob(key+'-*'))
        for i in range(2 if key in ('05','06') else 1):
            name=path.stem.replace('-print-two','')+(f'-{i+1}' if key in ('05','06') else '')+'.stl';prints[name]=path
    assert len(prints)==10
    archive(OUT/'attendance-camera-v26-print.zip',dict(prints,**notes))
    sources={p.name:p for p in [BASE/'attendance-camera-v26.f3d',BASE/'attendance-camera-v26.step',BASE/'README.md',BASE/'hardware.json',BASE/'PRINT-ADMIN-NOTES.md',BASE/'carrier-exploded.png',BASE/'assembly.png',BASE/'split-carrier-change.json']}
    sources['ASSEMBLY.md']=ROOT/'docs/hardware/v26/README.md'
    archive(OUT/'attendance-camera-v26-project.zip',sources)
    report=dict(revision='v26',native_checks='passed',mesh_checks='passed',slicer_geometry='passed',slicer_profiles='passed',physical_print_tested=False,
        files={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in BASE.rglob('*') if p.is_file() and p.name!='manifest.json' and '/config/' not in str(p)})
    (BASE/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print('All native, mesh, slice and ZIP integrity checks passed.')
if __name__=='__main__':main()
