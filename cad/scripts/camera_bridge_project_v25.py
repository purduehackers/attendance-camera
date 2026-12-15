"""Add narrow nonprinting blockers at three counterbore roofs, not all overhangs.

Requires a freshly sliced v25 normal/partial-counterbore audit as the template.
The printable mesh is preserved byte-for-byte inside the project.
"""
from pathlib import Path
import zipfile,xml.etree.ElementTree as E,json
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'output/v25/audit/v25-07-z+-normal-bridges8-partiallybridge'
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
E.register_namespace('',NS);E.register_namespace('p',P)
N={'m':NS};Q='{'+NS+'}'

def main():
    with zipfile.ZipFile(FOLDER/'audit.3mf') as z:files={n:z.read(n) for n in z.namelist()}
    main=E.fromstring(files['3D/3dmodel.model']);cfg=E.fromstring(files['Metadata/model_settings.config'])
    sub=E.fromstring(files['3D/Objects/object_1.model']);res=sub.find('m:resources',N)
    assembly=main.find('m:resources/m:object',N);comps=assembly.find('m:components',N);objcfg=cfg.find('object')
    meshes=[]
    for oid,(x,y) in enumerate([(10.8,34.8),(36.8,60.8),(62.8,34.8)],10):
        # Blocks only the automatic support contact at the 8-to-3.6 mm step.
        # It is not printable geometry and does not subtract from the solid.
        vertices=[(x+dx,y+dy,z) for z in (21.5,22.3) for dy in (-4.5,4.5) for dx in (-4.5,4.5)]
        triangles=[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)]
        obj=E.SubElement(res,Q+'object',{'id':str(oid),'type':'model'});mesh=E.SubElement(obj,Q+'mesh')
        vs=E.SubElement(mesh,Q+'vertices');ts=E.SubElement(mesh,Q+'triangles')
        for v in vertices:E.SubElement(vs,Q+'vertex',dict(zip('xyz',map(str,v))))
        for t in triangles:E.SubElement(ts,Q+'triangle',{f'v{i+1}':str(v) for i,v in enumerate(t)})
        E.SubElement(comps,Q+'component',{'{'+P+'}path':'/3D/Objects/object_1.model','objectid':str(oid),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'})
        part=E.SubElement(objcfg,'part',{'id':str(oid),'subtype':'support_blocker'})
        for k,v in [('name',f'Nonprinting counterbore bridge region {oid-9}'),('matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')]:E.SubElement(part,'metadata',{'key':k,'value':v})
        E.SubElement(part,'mesh_stat',{'face_count':'12','edges_fixed':'0','degenerate_facets':'0','facets_removed':'0','facets_reversed':'0','backwards_edges':'0'})
        meshes.append(dict(center_xy_mm=[x,y],bounds_z_mm=[21.5,22.3],width_xy_mm=9,type='support_blocker'))
    for name,element in [('3D/3dmodel.model',main),('3D/Objects/object_1.model',sub),('Metadata/model_settings.config',cfg)]:files[name]=E.tostring(element,encoding='utf-8',xml_declaration=True)
    out=ROOT/'cad/v25/process-source';out.mkdir(parents=True,exist_ok=True)
    path=out/'07-camera-block-bridge-regions.3mf'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in files.items():
            if name.endswith(('.gcode','.gcode.md5')):continue
            z.writestr(name,data)
    (out/'bridge-regions.json').write_text(json.dumps(dict(source=str(FOLDER.relative_to(ROOT)),regions=meshes,printable_geometry_modified=False),indent=2)+'\n')
    print(path)
if __name__=='__main__':main()
