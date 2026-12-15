"""Validate the imported Fusion solids against the exported CadQuery volumes."""
from pathlib import Path
import json,hashlib
import adsk.core,adsk.fusion
BASE=Path(__file__).resolve().parents[1]/'v27'
def run(_context):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct)
 assert app.activeDocument.name.startswith('Attendance camera v27 - thin magnetic prototype')
 reports=[]
 for expected in json.loads((BASE/'manifest.json').read_text()):
  matches=[o for o in d.rootComponent.allOccurrences if o.component.name==expected['name']]
  assert len(matches)==1,(expected['name'],len(matches))
  bodies=list(matches[0].component.bRepBodies)
  assert len(bodies)==1 and bodies[0].isSolid
  actual=bodies[0].volume*1000
  error=abs(actual-expected['volume_mm3'])
  assert error<.01,(expected['name'],error)
  reports.append(dict(part=expected['name'],solid=True,volume_mm3=actual,volume_difference_mm3=error))
 result=dict(document=app.activeDocument.name,parts=reports,passed=True,step_sha256=hashlib.sha256((BASE/'attendance-camera-v27.step').read_bytes()).hexdigest(),f3d_sha256=hashlib.sha256((BASE/'attendance-camera-v27.f3d').read_bytes()).hexdigest())
 (BASE/'native-validation.json').write_text(json.dumps(result,indent=2))
 print('Fusion contains all eight printable material solids with matching volumes.')
