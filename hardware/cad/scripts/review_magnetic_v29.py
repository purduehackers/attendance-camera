"""Review actual toolpaths and meshes, not a nominal support setting."""
from pathlib import Path
import json,re,collections,math,zipfile,hashlib
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v29';OUT=ROOT/'output/v29'
def paths(code):
 xyz=[0.,0.,0.];feature='';rel=True;elast=0;absolute=True;segments=[]
 for line in code.splitlines():
  if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip()
  if line.startswith(';TYPE:'):feature=line[6:].strip()
  if line.startswith('M83'):rel=True
  if line.startswith('M82'):rel=False
  if line.startswith('G90'):absolute=True
  if line.startswith('G91'):absolute=False
  if line.startswith('G92 '):
   m=re.search(r'E([-+\d.]+)',line)
   if m:elast=float(m[1])
  if re.match(r'^G[0123] ',line):
   vals={k:float(v) for k,v in re.findall(r'([XYZE])([-+\d.]+)',line.split(';')[0])}
   dest=[vals.get(a,xyz[i]) if absolute else xyz[i]+vals.get(a,0) for i,a in enumerate('XYZ')]
   e=vals.get('E',0 if rel else elast);de=e if rel else e-elast
   if de>0 and math.dist(xyz[:2],dest[:2])>0 and feature.lower() not in ('custom','flush','undefined',''):
    segments.append((xyz[:],dest[:],feature,de))
   if 'E' in vals:elast=e
   xyz=dest
 return segments
def run():
 OUT.mkdir(parents=True,exist_ok=True)
 reports=[];meshes=[]
 for p in (BASE/'stl').glob('*.stl'):
  s=trimesh.load(p);meshes.append(dict(file=p.name,watertight=s.is_watertight,winding=s.is_winding_consistent,components=len(s.split()),bounds=s.bounds.tolist()))
 for key in ('00','01','02','03','04','05','06'):
  folder=BASE/'slicer'/key;stats=json.loads((folder/'plate_1.statistics.json').read_text())['summary']
  settings=json.loads((folder/'resolved-settings.json').read_text());code=(folder/'plate_1.gcode').read_text()
  segs=paths(code);support=[p for a,b,f,e in segs if 'support' in f.lower() for p in (a,b)]
  allp=np.array([p for a,b,f,e in segs for p in (a,b)])
  supports_mm3=sum(v['volume'] for k,v in stats['features'].items() if 'support' in k.lower())
  maxbed=180 if key in ('00','03','04','05','06') else 350
  maxy=180 if maxbed==180 else 320
  bound=[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()]
  report=dict(part=key,hours=round(stats['time']/3600,2),filament_g=round(stats['weight'],2),support_cm3=round(supports_mm3/1000,4),support_g=round(sum(v['weight'] for k,v in stats['features'].items() if 'support' in k.lower()),4),support_enabled=settings.get('enable_support'),bounds=bound,printer=settings.get('printer_model'),fits_xy=bound[0][0]>=0 and bound[0][1]>=0 and bound[1][0]<=maxbed and bound[1][1]<=maxy)
  reports.append(report)
  if support:
   p=np.array(support);np.save(OUT/f'support-points-{key}.npy',p)
   fig=plt.figure(figsize=(12,5));a=fig.add_subplot(121,projection='3d');a.scatter(p[::2,0],p[::2,1],p[::2,2],s=.8,c=p[::2,2],cmap='viridis');a.set(xlabel='X mm',ylabel='Y mm',zlabel='Z mm',title=f'{key} generated support extrusion')
   a=fig.add_subplot(122);a.scatter(p[:,0],p[:,1],s=.6,c=p[:,2],cmap='viridis');a.set_aspect('equal');a.set(xlabel='X mm',ylabel='Y mm',title=f'{supports_mm3/1000:.3f} cm³ support material')
   fig.tight_layout();fig.savefig(OUT/f'support-locations-{key}.png',dpi=140);plt.close(fig)
 (BASE/'mesh-validation.json').write_text(json.dumps(meshes,indent=2))
 result=dict(parts=reports,total_support_cm3=round(sum(r['support_cm3'] for r in reports),4),all_meshes_manifold=all(m['watertight'] and m['winding'] and m['components']==1 for m in meshes),all_plate_paths_fit=all(r['fits_xy'] for r in reports),physical_print_tested=False)
 (BASE/'slicer-validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':run()
