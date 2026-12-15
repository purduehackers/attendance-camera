"""Slice the camera block with checked local counterbore bridging regions."""
from pathlib import Path
import os,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v25'
APP=Path(os.environ.get('BAMBU_STUDIO_APP','/tmp/attendance-v25-support-audit/mount/BambuStudio.app'))

def main():
    angle=sys.argv[1] if len(sys.argv)>1 else '0'
    seam=sys.argv[2] if len(sys.argv)>2 else 'aligned'
    out=(ROOT/f'output/v25/audit/v25-07-angle{angle}-{seam}') if len(sys.argv)>1 else BASE/'slicer/07';out.mkdir(parents=True,exist_ok=True)
    p=json.loads((ROOT/'cad/v24/slicer/07/process.json').read_text())
    p.update(name='Attendance v25 camera block counterbore bridges',enable_support='1',support_type='normal(auto)',support_style='snug',
        bridge_no_support='1',max_bridge_length='8',support_critical_regions_only='0',counterbore_hole_bridging='partiallybridge',bridge_angle=angle,seam_position=seam)
    (out/'process.json').write_text(json.dumps(p,indent=2)+'\n')
    cmd=[str(APP/'Contents/MacOS/BambuStudio'),'--datadir',str(out/'config'),'--debug','2',
        '--load-settings',str(ROOT/'cad/v24/slicer/machine.json')+';'+str(out/'process.json'),
        '--load-filaments',str(ROOT/'cad/v24/slicer/filament.json'),'--curr-bed-type','Textured PEI Plate',
        '--arrange','0','--ensure-on-bed','--slice','0','--export-3mf','attendance-v25-07-H2D-Pro.3mf',
        '--export-settings',str(out/'resolved-settings.json'),'--outputdir',str(out),str(BASE/'process-source/07-camera-block-bridge-regions.3mf')]
    (out/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    with (out/'slice-output.txt').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    assert r.returncode==0
    print(out/'attendance-v25-07-H2D-Pro.3mf')
if __name__=='__main__':main()
