"""Read the current approved assembly; preserve actual reference shapes."""
from pathlib import Path
import json
import cadquery as cq
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'cad/v28/references'
def extract():
 reader=STEPCAFControl_Reader();reader.SetNameMode(True)
 doc=TDocStd_Document(TCollection_ExtendedString('doc'))
 reader.ReadFile(str(ROOT/'cad/v26/attendance-camera-v26.step'));reader.Transfer(doc)
 st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());out=[]
 def name(l):
  a=TDataStd_Name();return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else 'unnamed'
 def walk(l,loc=TopLoc_Location()):
  nl=l;ll=loc.Multiplied(st.GetLocation_s(l))
  if st.IsReference_s(l):nl=TDF_Label();st.GetReferredShape_s(l,nl)
  nm=name(nl);seq=TDF_LabelSequence()
  if st.IsAssembly_s(nl):
   st.GetComponents_s(nl,seq)
   for i in range(1,seq.Length()+1):walk(seq.Value(i),ll)
  else:
   for k,s in enumerate(cq.Shape.cast(st.GetShape_s(nl).Moved(ll)).Solids()):
    key=f'{len(out):03d}';s.exportBrep(str(OUT/f'{key}.brep'));b=s.BoundingBox()
    out.append(dict(id=key,name=nm,body=k,bounds=[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]))
 seq=TDF_LabelSequence();st.GetFreeShapes(seq)
 for i in range(1,seq.Length()+1):walk(seq.Value(i))
 (OUT/'manifest.json').write_text(json.dumps(out,indent=2))
 for r in out:
  if any(t in r['name'] for t in ('Raspberry','Waveshare','clamp','shoe','knob','logo','INIU')):print(r)
if __name__=='__main__':extract()
