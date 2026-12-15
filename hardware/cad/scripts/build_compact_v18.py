"""Append exterior case chamfers to an untouched v17 archive in a new document."""
from pathlib import Path
import sys,json,hashlib,shutil
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v18'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import col,VI

def run(_context: str):
 OUT.mkdir(exist_ok=True);app=adsk.core.Application.get();source=ROOT/'v17/attendance-camera-v17.f3d'
 doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
 doc.name='Doorframe Camera - chamfered case v18';d=adsk.fusion.Design.cast(app.activeProduct)
 c=next(o.component for o in d.rootComponent.occurrences if o.component.name.startswith('01 '));body=c.bRepBodies.item(0)
 before={o.component.name:sum(b.volume for b in o.component.bRepBodies) for o in d.rootComponent.occurrences}
 reports=[]
 def bounds(e):return [[v*10 for v in p.asArray()] for p in (e.boundingBox.minPoint,e.boundingBox.maxPoint)]
 def add(name,edges,size):
  assert edges,name
  record=dict(name=name,distance_mm=size,angle_deg=45,edge_count=len(edges),original_edge_bounds_mm=[bounds(e) for e in edges])
  v=body.volume;inp=c.features.chamferFeatures.createInput2();inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col(edges),VI(f'{size} mm'),False)
  feature=c.features.chamferFeatures.add(inp);feature.name=name
  assert feature.healthState==adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState,feature.errorOrWarningMessage
  record['removed_volume_mm3']=(v-body.volume)*1000;assert record['removed_volume_mm3']>0
  reports.append(record)
 # Only the eight outside perimeter edges, excluding both yellow logo pockets.
 edges=[]
 for e in body.edges:
  lo,hi=bounds(e)
  if abs(lo[1]+39.2)<1e-5 and abs(hi[1]+39.2)<1e-5 and (lo[0]<.001 or hi[0]>167.999 or lo[2]<-59.999 or hi[2]>190.499):edges.append(e)
 assert len(edges)==8,len(edges)
 add('v18 front exterior perimeter - 3 mm chamfer',edges,3)
 # Break the twelve sharp side-cutout edges. Keep rear glass datum, rails,
 # circular insert entries and rounded tangent seams at their existing dimensions.
 edges=[]
 for e in body.edges:
  lo,hi=bounds(e)
  side=(abs(lo[0])<1e-5 and abs(hi[0])<1e-5) or (abs(lo[0]-168)<1e-5 and abs(hi[0]-168)<1e-5)
  planes=[adsk.core.Plane.cast(f.geometry) for f in e.faces]
  if side and all(planes) and len(planes)==2 and lo[1]>=-.60001 and hi[2]<100 and not (abs(lo[1]-58.4)<1e-5 and abs(hi[1]-58.4)<1e-5):edges.append(e)
 assert len(edges)==12,len(edges)
 add('v18 exposed side cutouts - 0.5 mm chamfer',edges,.5)
 unchanged=[]
 for o in d.rootComponent.occurrences:
  if o.component==c:continue
  v=sum(b.volume for b in o.component.bRepBodies);assert abs(v-before[o.component.name])<1e-8,o.component.name
  unchanged.append(o.component.name)
 assert body.isSolid and c.bRepBodies.count==1
 report=dict(revision='v18',source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),chamfers=reports,
  modified_component=c.name,unchanged_components=unchanged,front_chamfer_mm=3,side_cutout_chamfer_mm=.5,
  glass_datum_rails_holes_mounts_preserved=True,original_volume_cm3=before[c.name],final_volume_cm3=body.volume)
 (OUT/'chamfer-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 for name in ('insert-sites.json','reference-preservation.json','hardware.json'):
  data=json.loads((ROOT/'v17'/name).read_text())
  if isinstance(data,dict) and 'revision' in data:data['revision']='v18'
  (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
 layout=json.loads((ROOT/'v17/layout.json').read_text());layout.update(revision='v18',front_exterior_chamfer_mm=3,side_cutout_chamfer_mm=.5)
 (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
 print(json.dumps({'document':doc.name,'chamfers':reports,'solid':body.isSolid}))
