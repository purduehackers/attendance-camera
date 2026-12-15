"""Package the checked v25 geometry, slicer projects and editable CAD."""
from pathlib import Path
import hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v25';OUT=ROOT/'output/v25'
sys.path.insert(0,str(ROOT/'scripts'))
from check_artifacts import check_mesh

def archive(path,files):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,source in files.items():z.write(source,name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(files)
        for name,source in files.items():assert hashlib.sha256(z.read(name)).digest()==hashlib.sha256(source.read_bytes()).digest()
    print(path)

def main():
    native=json.loads((BASE/'validation.json').read_text())
    assert not native['health_warnings'] and not native['interference']
    assert len(native['intentional_insert_contacts'])==21
    assert len(native['motion_checks'])==12 and all(not x['interference'] for x in native['motion_checks'])
    assert native['model_builder_sha256']==hashlib.sha256((ROOT/'cad/scripts/build_camera_v25.py').read_bytes()).hexdigest()
    changes=json.loads((BASE/'camera-block-change.json').read_text())
    assert changes['changed_parts']==['07'] and changes['all_fastener_surfaces_unchanged']
    assert len(changes['protected_regions'])==4
    assert all(c['symmetric_difference_mm3']<1e-5 for c in changes['protected_regions'])
    for c in changes['component_changes']:
        if c['part']!='07':assert abs(c['volume_change_mm3'])<1e-5
    holes=json.loads((BASE/'heatset-validation.json').read_text())
    assert holes['through_holes'] and len(holes['checks'])==21
    assert all(x['through_bore_interference_mm3']<1e-4 and x['installation_tip_interference_mm3']<1e-4 for x in holes['checks'])
    tools=json.loads((BASE/'tool-access-validation.json').read_text())
    assert len(tools)==29 and all(not x['interference'] for x in tools)
    meshes=list((BASE/'stl').glob('*.stl'));assert len(meshes)==11
    for p in meshes:check_mesh(p)
    sliced=json.loads((BASE/'slicer-validation.json').read_text());assert len(sliced['parts'])==7
    assert len(json.loads((BASE/'slicer-geometry-validation.json').read_text()))==7
    for p in sliced['parts']:
        assert p['slicer_return_code']==0 and not p['warning_message']
        project=BASE/p['project'];assert p['project_sha256']==hashlib.sha256(project.read_bytes()).hexdigest()
        with zipfile.ZipFile(project) as z:config=json.loads(z.read('Metadata/project_settings.config'))
        assert config['enable_support']=='1'
        assert config['bridge_no_support']==('1' if p['part_id'] in ('01','05','07') else '0')
        assert config['support_critical_regions_only']=='0'
        assert config['support_type']=='normal(auto)'
        if p['part_id']=='07':assert config['counterbore_hole_bridging']=='partiallybridge'
    gap=json.loads((BASE/'slicer/01/bridge-gap-review.json').read_text())
    assert max(x['gap_mm'] for x in gap['longest_gaps'])<10
    carrier_gap=json.loads((BASE/'slicer/04/bridge-gap-review.json').read_text())
    assert max(x['gap_mm'] for x in carrier_gap['longest_gaps'])<5
    clamp_gap=json.loads((BASE/'slicer/05/bridge-gap-review.json').read_text())
    assert clamp_gap['placed_objects']==2
    assert max(x['gap_mm'] for x in clamp_gap['longest_gaps'])<3
    assert sliced['freshly_sliced_parts']==['07']
    bridge=json.loads((BASE/'slicer/07/counterbore-bridge-review.json').read_text())
    assert bridge['source_mesh_matches'] and len(bridge['nonprinting_blockers'])==3
    assert bridge['max_gap_mm']<7.1 and bridge['support_extrusion_cm3']==0
    assert all(not h['intrusion'] and h['minimum_toolpath_clear_diameter_mm']>3.5 for h in bridge['screw_holes'])
    assert next(p['support_extrusion_cm3'] for p in sliced['parts'] if p['part_id']=='07')==0
    assert len(sliced['reused_projects'])==6
    for p in meshes:
        if p.name[:2]!='07':
            assert p.read_bytes()[80:]==(ROOT/'cad/v24/stl'/p.name).read_bytes()[80:]
    assert next(p['support_extrusion_cm3'] for p in sliced['parts'] if p['part_id']=='01')<1.5
    OUT.mkdir(parents=True,exist_ok=True)
    prints={p.name:p for p in (BASE/'multicolor').glob('*.3mf')}
    for key in ('03','04','05','06','07'):
        p=next((BASE/'stl').glob(key+'-*'))
        for i in range(2 if key in ('05','06') else 1):
            name=p.stem.replace('-print-two','')+(f'-{i+1}' if key in ('05','06') else '')+'.stl';prints[name]=p
    assert len(prints)==9
    prints['READ-BEFORE-PRINTING.md']=BASE/'PRINT-ADMIN-NOTES.md'
    archive(OUT/'attendance-camera-v25-print.zip',prints)
    projects={p.name:p for p in (BASE/'slicer').glob('[0-9][0-9]/*.3mf')}
    assert len(projects)==7
    projects.update({'READ-BEFORE-PRINTING.md':BASE/'PRINT-ADMIN-NOTES.md','support-comparison.png':BASE/'support-comparison.png','slicer-validation.json':BASE/'slicer-validation.json'})
    archive(OUT/'attendance-camera-v25-H2D-Pro.zip',projects)
    sources={f'attendance-camera-v25.{ext}':BASE/f'attendance-camera-v25.{ext}' for ext in ['f3d','step']}
    sources.update({p.name:p for p in [BASE/'README.md',BASE/'hardware.json',BASE/'PRINT-ADMIN-NOTES.md',BASE/'assembly.png',BASE/'support-comparison.png',BASE/'camera-block-change.json']})
    archive(OUT/'attendance-camera-v25-project.zip',sources)
    files={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in BASE.rglob('*') if p.is_file() and p.name!='manifest.json'}
    (BASE/'manifest.json').write_text(json.dumps(dict(revision='v25',files=files,native_validation='passed',meshes_validated=True,slicer_validation='passed',physical_fit_tested=False),indent=2)+'\n')
    print('Native checks, 21 bores, meshes, slicer geometry/settings and archive hashes passed.')
if __name__=='__main__':main()
