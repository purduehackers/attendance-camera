"""Compare orientation and support choices in isolated CLI projects, never the GUI."""
from pathlib import Path
import argparse,hashlib,json,subprocess
import cadquery as cq
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v28'
def run(key):
 folder=ROOT/'output/v28'/('compare-'+key);folder.mkdir(exist_ok=True)
 profile=BASE/'slicer/H2D'
 process=json.loads((profile/'process.json').read_text())
 if key=='upright-tree':process.update(support_type='tree(auto)',support_style='organic')
 s=cq.Shape.importBrep(str(BASE/'parts/01-main-chassis.brep'))
 if key=='back-down':s=s.rotate((0,0,0),(1,0,0),-90)
 b=s.BoundingBox();s=s.translate((-b.xmin,-b.ymin,-b.zmin))
 s.exportStl(str(folder/'comparison.stl'),tolerance=.035,angularTolerance=.1)
 (folder/'process.json').write_text(json.dumps(process,indent=2))
 cmd=['/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer','--datadir',str(folder/'config'),'--debug','2','--load-settings',str(profile/'machine.json')+';'+str(folder/'process.json'),'--load-filaments',str(profile/'filament.json'),'--arrange','1','--orient','0','--ensure-on-bed','--slice','0','--export-statistics','--export-3mf','comparison-only.3mf','--outputdir',str(folder),str(folder/'comparison.stl')]
 (folder/'command.json').write_text(json.dumps(cmd,indent=2))
 with (folder/'slice.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 assert r.returncode==0,r.returncode
 stats=json.loads((folder/'plate_1.statistics.json').read_text())['summary']
 report=dict(choice=key,source_sha256=hashlib.sha256((BASE/'parts/01-main-chassis.brep').read_bytes()).hexdigest(),hours=round(stats['time']/3600,3),weight_g=round(stats['weight'],3),support_g=round(sum(v['weight'] for k,v in stats['features'].items() if 'support' in k.lower()),4),settings=dict(support_type=process['support_type'],support_style=process['support_style'],support_threshold_angle=process['support_threshold_angle'],enable_support=process['enable_support']))
 (folder/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('choice',choices=['upright-normal','upright-tree','back-down']);run(a.parse_args().choice)
