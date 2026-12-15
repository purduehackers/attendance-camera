"""Write aligned black/yellow model parts as editable Bambu 3MF assemblies."""
from pathlib import Path
import struct,zipfile,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v20'
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
E.register_namespace('',NS);E.register_namespace('p',P)
IDENT='1 0 0 0 1 0 0 0 1 0 0 0'
def make(key):
 keys=[key]+(['F1','F2'] if key=='01' else ['R1','R2']);out=BASE/'multicolor';out.mkdir(exist_ok=True)
 root=E.Element('model',{'unit':'millimeter','xmlns':NS,'xmlns:p':P,'requiredextensions':'p'});resources=E.SubElement(root,'resources')
 assembly=E.SubElement(resources,'object',{'id':'4','type':'model'});comps=E.SubElement(assembly,'components')
 model=E.Element('model',{'unit':'millimeter','xmlns':NS});res=E.SubElement(model,'resources');cfg=E.Element('config');objcfg=E.SubElement(cfg,'object',{'id':'4'})
 def metadata(parent,k,v):E.SubElement(parent,'metadata',{'key':k,'value':str(v)})
 metadata(objcfg,'name','v20 '+key+' black with yellow logo');metadata(objcfg,'extruder','1')
 for i,k in enumerate(keys,1):
  path=next((BASE/'stl').glob(k+'-*.stl'));data=path.read_bytes();n=struct.unpack_from('<I',data,80)[0];verts=[];indices={};triangles=[]
  for j in range(n):
   f=struct.unpack_from('<12fH',data,84+50*j);tri=[]
   for start in (3,6,9):
    v=tuple(f[start:start+3])
    if v not in indices:indices[v]=len(verts);verts.append(v)
    tri.append(indices[v])
   triangles.append(tri)
  obj=E.SubElement(res,'object',{'id':str(i),'type':'model','name':path.stem});mesh=E.SubElement(obj,'mesh');vs=E.SubElement(mesh,'vertices');ts=E.SubElement(mesh,'triangles')
  for v in verts:E.SubElement(vs,'vertex',dict(zip('xyz',(format(t,'.9g') for t in v))))
  for t in triangles:E.SubElement(ts,'triangle',{f'v{j+1}':str(v) for j,v in enumerate(t)})
  E.SubElement(comps,'component',{'p:path':'/3D/Objects/object_1.model','objectid':str(i),'transform':IDENT})
  part=E.SubElement(objcfg,'part',{'id':str(i),'subtype':'normal_part'})
  metadata(part,'name',path.stem);metadata(part,'extruder',1 if i==1 else 2);metadata(part,'matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
 build=E.SubElement(root,'build');E.SubElement(build,'item',{'objectid':'4','transform':IDENT,'printable':'1'});E.SubElement(model,'build')
 plate=E.SubElement(cfg,'plate');metadata(plate,'plater_id',1);metadata(plate,'plater_name',f'{key} black and yellow');inst=E.SubElement(plate,'model_instance');metadata(inst,'object_id',4);metadata(inst,'instance_id',0);metadata(inst,'identify_id',1)
 E.SubElement(cfg,'assemble')
 content=b'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="text/xml"/></Types>'
 rel=b'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
 objrel=b'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/Objects/object_1.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
 path=out/f'{key}-black-with-yellow-logo.3mf'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml',content);z.writestr('_rels/.rels',rel);z.writestr('3D/_rels/3dmodel.model.rels',objrel)
  z.writestr('3D/3dmodel.model',E.tostring(root,encoding='utf-8',xml_declaration=True));z.writestr('3D/Objects/object_1.model',E.tostring(model,encoding='utf-8',xml_declaration=True));z.writestr('Metadata/model_settings.config',E.tostring(cfg,encoding='utf-8',xml_declaration=True))
 print(path)
if __name__=='__main__':
 for k in ('01','02'):make(k)
