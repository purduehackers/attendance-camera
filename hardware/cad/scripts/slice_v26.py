"""A1 Mini / 0.4 E3D HF ObXidian / Bambu PETG Basic, offline only.

Retains Bambu's conservative 13 mm3/s Basic limit. No PETG-HF substitution.
01/02 retain their verified H2D Pro multicolor projects.
"""
from pathlib import Path
import os,json,argparse,subprocess,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v26';OUT=BASE/'slicer'
APP=Path(os.environ.get('BAMBU_STUDIO_APP','/tmp/attendance-v26-audit/mount/BambuStudio.app'))
PROFILES=APP/'Contents/Resources/profiles/BBL';BIN=APP/'Contents/MacOS/BambuStudio'
def prepare():
    OUT.mkdir(parents=True,exist_ok=True);index={p.stem:p for p in PROFILES.rglob('*.json')};sources={}
    def flatten(name):
        path=index[name];data=json.loads(path.read_text());sources[str(path.relative_to(PROFILES))]=hashlib.sha256(path.read_bytes()).hexdigest()
        result=flatten(data['inherits']) if data.get('inherits') else {}
        for inc in data.get('include',[]):result.update(flatten(inc))
        result.update(data);result.pop('inherits',None);result.pop('include',None);return result
    machine=flatten('Bambu Lab A1 mini 0.4 nozzle');machine.update(nozzle_type='hardened_steel')
    process=flatten('0.20mm Standard @BBL A1M')
    process.update(name='Attendance v26 A1 Mini PETG Basic',wall_loops='4',top_shell_layers='6',bottom_shell_layers='6',
        sparse_infill_density='30%',sparse_infill_pattern='gyroid',brim_type='outer_only',brim_width='5',brim_object_gap='0.15',
        enable_support='1',support_type='normal(auto)',support_style='snug',support_threshold_angle='40',
        support_on_build_plate_only='0',support_critical_regions_only='0',support_top_z_distance='0.2',support_bottom_z_distance='0.2',
        support_object_xy_distance='0.35',support_interface_top_layers='3',support_interface_bottom_layers='2',
        support_interface_spacing='0.3',support_base_pattern_spacing='2.5',elephant_foot_compensation='0.1',
        enable_prime_tower='0',print_sequence='by layer',bridge_no_support='1',max_bridge_length='8',
        counterbore_hole_bridging='partiallybridge',bridge_angle='0',seam_position='aligned')
    for key,value in dict(outer_wall_speed='60',inner_wall_speed='100',initial_layer_speed='25',initial_layer_infill_speed='40',
        top_surface_speed='60',bridge_speed='25',support_interface_speed='50',support_speed='80').items():
        process[key]=[value]*len(process[key]) if isinstance(process.get(key),list) else value
    filament=flatten('Bambu PETG Basic @BBL A1M 0.4 nozzle')
    filament.update(name='Attendance Bambu PETG Basic - A1 Mini E3D HF ObXidian 0.4',filament_colour=['#202428'],filament_max_volumetric_speed=['13'])
    for name,data in [('machine',machine),('process',process),('filament',filament)]:
        (OUT/f'{name}.json').write_text(json.dumps(data,indent=2)+'\n')
    (OUT/'profile-sources.json').write_text(json.dumps(dict(release='https://github.com/bambulab/BambuStudio/releases/tag/v02.09.01.70',profiles=sources,
        material='Bambu PETG Basic',nozzle='E3D High Flow ObXidian A1 0.4 mm',flow_limit_mm3_s=13,
        basis='Official Bambu A1 Mini PETG Basic baseline; custom conservative profile, not E3D tuned MakerWorld preset',
        e3d_support='https://e3d-online.com/pages/bambu-lab-a1-support-obxidian-nozzle',physical_flow_calibrated=False),indent=2)+'\n')
    for key in ('01','02'):
        dst=OUT/key;dst.mkdir(exist_ok=True)
        source=next((ROOT/'cad/v25/slicer'/key).glob('*.3mf'))
        shutil.copy2(source,dst/source.name)
    print('Prepared official A1 Mini PETG Basic baseline: 245 C, 13 mm3/s, hardened steel 0.4')
def slice_part(key):
    part=OUT/key;part.mkdir(exist_ok=True)
    process=json.loads((OUT/'process.json').read_text())
    if key in ('05','06'):process.update(wall_loops='6',sparse_infill_density='50%')
    model=next((BASE/'stl').glob(key+'-*'))
    if key=='07':model=ROOT/'cad/v25/process-source/07-camera-block-bridge-regions.3mf'
    (part/'process.json').write_text(json.dumps(process,indent=2)+'\n')
    cmd=[str(BIN),'--datadir',str(part/'config'),'--debug','2','--load-settings',str(OUT/'machine.json')+';'+str(part/'process.json'),
        '--load-filaments',str(OUT/'filament.json'),'--curr-bed-type','Textured PEI Plate','--arrange','1','--ensure-on-bed','--slice','0',
        '--export-3mf',f'attendance-v26-{key}-A1-Mini.3mf','--export-settings',str(part/'resolved-settings.json'),'--outputdir',str(part),str(model)]
    if key in ('05','06'):cmd[-1:-1]=['--clone-objects','2']
    (part/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    with (part/'slice-output.txt').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    assert r.returncode==0,(key,r.returncode)
    print(part/f'attendance-v26-{key}-A1-Mini.3mf',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prepare',action='store_true');p.add_argument('--part');a=p.parse_args()
    if a.prepare:prepare()
    if a.part:slice_part(a.part)
