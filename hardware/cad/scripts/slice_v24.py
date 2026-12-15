"""Reproducible offline H2D Pro/PETG slicing with official Bambu Studio profiles.

Usage: python3 slice_v24.py --prepare; python3 slice_v24.py --part 01
Bambu Studio 02.09.01.70 must be mounted at STUDIO or pass BAMBU_STUDIO_APP.
No printer/network job is sent.
"""
from pathlib import Path
import os,json,argparse,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'cad/v24/slicer'
APP=Path(os.environ.get('BAMBU_STUDIO_APP','/tmp/attendance-h2d-audit/studio/BambuStudio.app'))
PROFILES=APP/'Contents/Resources/profiles/BBL';BIN=APP/'Contents/MacOS/BambuStudio'
def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    index={p.stem:p for p in PROFILES.rglob('*.json')}
    sources={}
    def flatten(name):
        p=index[name];data=json.loads(p.read_text());sources[str(p.relative_to(PROFILES))]=hashlib.sha256(p.read_bytes()).hexdigest()
        merged=flatten(data['inherits']) if data.get('inherits') else {}
        for include in data.get('include',[]):merged.update(flatten(include))
        merged.update(data);merged.pop('inherits',None);merged.pop('include',None)
        return merged
    machine=flatten('Bambu Lab H2D Pro 0.4 nozzle')
    process=flatten('0.20mm Standard @BBL H2DP')
    filament=flatten('Generic PETG @BBL H2DP')
    process.update(name='Attendance v24 PETG 0.20 H2D Pro',wall_loops='4',top_shell_layers='6',bottom_shell_layers='6',
        sparse_infill_density='30%',sparse_infill_pattern='gyroid',brim_type='outer_only',brim_width='10',brim_object_gap='0.15',
        enable_support='1',support_type='normal(auto)',support_style='snug',support_threshold_angle='40',
        support_on_build_plate_only='0',support_top_z_distance='0.2',support_bottom_z_distance='0.2',
        support_object_xy_distance='0.35',support_interface_top_layers='3',support_interface_bottom_layers='2',
        support_interface_spacing='0.3',support_base_pattern_spacing='2.5',
        elephant_foot_compensation='0.1',enable_prime_tower='0',print_sequence='by layer')
    # Keep all five standard/high-flow variant entries consistent with Bambu's
    # machine profile. Use slower walls and first layer for generic PETG.
    for key,value in dict(outer_wall_speed='60',inner_wall_speed='100',initial_layer_speed='25',initial_layer_infill_speed='40',
                          top_surface_speed='60',bridge_speed='25',support_interface_speed='50',support_speed='80').items():
        process[key]=[value]*len(process.get(key,[''])) if isinstance(process.get(key),list) else value
    filament.update(additional_cooling_fan_speed=['0'],chamber_temperatures=['0'],activate_chamber_temp_control=['0'])
    for name,data in [('machine',machine),('process',process),('filament',filament)]:
        (OUT/f'{name}.json').write_text(json.dumps(data,indent=2)+'\n')
    yellow=dict(filament);yellow.update(name='Attendance yellow PETG',filament_colour=['#FFEE00'])
    filament.update(filament_colour=['#202428'])
    (OUT/'filament.json').write_text(json.dumps(filament,indent=2)+'\n')
    (OUT/'yellow.json').write_text(json.dumps(yellow,indent=2)+'\n')
    (OUT/'profile-sources.json').write_text(json.dumps({'release':'https://github.com/bambulab/BambuStudio/releases/tag/v02.09.01.70','profiles':sources},indent=2)+'\n')
    print(json.dumps({k:filament.get(k) for k in ('nozzle_temperature','textured_plate_temp','filament_max_volumetric_speed','fan_min_speed','fan_max_speed','additional_cooling_fan_speed')},indent=2))
def slice_part(key):
    model=next((ROOT/('cad/v24/multicolor' if key in ('01','02') else 'cad/v24/stl')).glob(key+'-*'));part=OUT/key;part.mkdir(exist_ok=True)
    p=json.loads((OUT/'process.json').read_text())
    if key in ('05','06'):
        p.update(brim_width='5',wall_loops='6',sparse_infill_density='50%')
    elif key=='03':p.update(brim_width='5')
    elif key=='02':p.update(enable_support='1')
    if key=='01':p.update(bridge_no_support='1',max_bridge_length='10')
    if key=='05':p.update(bridge_no_support='1',max_bridge_length='8')
    if key=='07':p.update(support_type='tree(auto)',support_style='tree_slim',support_critical_regions_only='0')
    if key in ('01','02'):p.update(enable_prime_tower='1',prime_tower_width='30',prime_tower_brim_width='5',wipe_tower_x=['280'],wipe_tower_y=['250'])
    (part/'process.json').write_text(json.dumps(p,indent=2)+'\n')
    cmd=[str(BIN),'--datadir','/tmp/attendance-v24-support-audit/config-'+key,'--debug','2',
         '--load-settings',str(OUT/'machine.json')+';'+str(part/'process.json'),
         '--load-filaments',str(OUT/'filament.json')+(';' + str(OUT/'yellow.json') if key in ('01','02') else ''),'--curr-bed-type','Textured PEI Plate',
         '--arrange','1','--ensure-on-bed','--slice','0','--export-3mf',f'attendance-v24-{key}-H2D-Pro.3mf',
         '--export-settings',str(part/'resolved-settings.json'),'--outputdir',str(part),str(model)]
    if key in ('05','06'):cmd[-1:-1]=['--clone-objects','2']
    (part/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    with (part/'slice-output.txt').open('w') as log:result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
    print(key,'exit',result.returncode,flush=True)
    raise SystemExit(result.returncode)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');parser.add_argument('--part');args=parser.parse_args()
    if args.prepare:prepare()
    if args.part:slice_part(args.part)
