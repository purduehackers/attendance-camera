"""Package verified v29 print, printer-specific, and editable project deliverables."""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v29';OUT=ROOT/'output/v29'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def archive(path,files):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for name,p in sorted(files.items()):z.write(p,name)
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and set(z.namelist())==set(files)
  for name,p in files.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest(p)
 return dict(path=str(path),bytes=path.stat().st_size,sha256=digest(path),files=len(files))
def run():
 geometry=json.loads((BASE/'geometry-validation.json').read_text());assert geometry['passed']
 native=json.loads((BASE/'native-validation.json').read_text());assert native['passed']
 assert native['step_sha256']==digest(BASE/'attendance-camera-v29.step')
 assert native['f3d_sha256']==digest(BASE/'attendance-camera-v29.f3d')
 slices=json.loads((BASE/'slicer-validation.json').read_text());assert slices['all_meshes_manifold'] and slices['all_plate_paths_fit']
 checked=json.loads((BASE/'slicer-geometry-validation.json').read_text());assert len(checked)==7
 for plate in checked:
  p=next((BASE/'slicer'/plate['plate']).glob('*.3mf'));assert digest(p)==plate['project_sha256']
  for part in plate['parts']:assert digest(BASE/'stl'/f"{part['name']}.stl")==part['stl_sha256']
 flat=json.loads((BASE/'flat-print-validation.json').read_text())
 assert flat['all_posts_without_generated_support'] and flat['supports_were_enabled']
 assert flat['project_sha256']==digest(next((BASE/'slicer/01').glob('*.3mf')))
 assert flat['stl_sha256']==digest(BASE/'stl/01-main-chassis.stl')
 assert flat['gcode_sha256']==digest(BASE/'slicer/01/plate_1.gcode')
 common={'READ-BEFORE-PRINTING.md':BASE/'PRINT-NOTES.md','ASSEMBLY.md':ROOT/'docs/hardware/v29/README.md','attachment-options.md':ROOT/'docs/hardware/v29/attachment-options.md','hardware.json':BASE/'hardware.json'}
 reports=[]
 for printer,keys in [('H2D-Pro',('01','02')),('A1-Mini',('00','03','04','05','06'))]:
  files=dict(common)
  for key in keys:
   p=next((BASE/'slicer'/key).glob('*.3mf'));files[p.name]=p
  files['00-fit-coupon.stl']=BASE/'stl/00-fit-coupon.stl'
  reports.append(archive(OUT/f'attendance-camera-v29-{printer}.zip',files))
 files=dict(common)
 files.update({f'stl/{p.name}':p for p in (BASE/'stl').glob('*.stl')})
 files.update({f'multicolor/{p.name}':p for p in (BASE/'multicolor').glob('*.3mf')})
 reports.append(archive(OUT/'attendance-camera-v29-print.zip',files))
 project={}
 def add(p):project[str(p.relative_to(ROOT))]=p
 for p in BASE.glob('*'):
  if p.is_file() and p.name!='delivery-validation.json' and p.suffix in ('.md','.json','.f3d','.step','.png'):add(p)
 for directory in ('parts','references'):
  for p in (BASE/directory).glob('*'):
   if p.is_file():add(p)
 for p in (ROOT/'cad/scripts').glob('*magnetic*v29.py'):add(p)
 for p in [ROOT/'cad/scripts/audit_flat_print_v29.py',ROOT/'cad/scripts/fusion_client.py',ROOT/'cad/v26/attendance-camera-v26.step']:add(p)
 for old in ('v23','v26'):
  for name in ('machine','process','filament'):add(ROOT/f'cad/{old}/slicer/{name}.json')
 for p in (ROOT/'docs/hardware/v29').glob('*.md'):add(p)
 for key in ('H2D','A1'):
  for p in (BASE/'slicer'/key).glob('*.json'):add(p)
 reports.append(archive(OUT/'attendance-camera-v29-project.zip',project))
 result=dict(revision='v29',prototype=True,physical_print_tested=False,geometry_and_native='passed',mesh_and_project_match='passed',flat_print=flat,slices=slices,packages=reports)
 (BASE/'delivery-validation.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(reports,indent=2))
if __name__=='__main__':run()
