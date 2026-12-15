"""Slice unchanged v29 small parts with Ray's saved live A1 Mini speed settings.

The input project was saved from Orca before switching away from the calibration
cube. Its resolved settings preserve the user's temperature, flow and PA values.
Only the existing v29 strength, support and adhesion settings override them.
"""
from pathlib import Path
import json, hashlib, zipfile, subprocess, re
import xml.etree.ElementTree as E
import trimesh

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'cad/v29'
OUT = BASE / 'slicer/A1-Speed'
SOURCE = ROOT / 'output/v29/OrcaCube-preserved-before-v29-preview.3mf'
BIN = '/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer'
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

def put_small_parts_first():
    """Swap the two packed plates without changing their local toolpaths."""
    project=OUT/'attendance-v29-A1-Mini-Speed.3mf'
    with zipfile.ZipFile(project) as z:
        files={name:z.read(name) for name in z.namelist()}
    config=E.fromstring(files['Metadata/model_settings.config'])
    plates=config.findall('plate');assert len(plates)==2
    md=lambda e:{m.get('key'):m.get('value') for m in e.findall('metadata')}
    names={o.get('id'):md(o)['name'] for o in config.findall('object')}
    members=[[md(i)['object_id'] for i in p.findall('model_instance')] for p in plates]
    if all(names[oid].startswith('03') for oid in members[1]):
        return
    assert all(names[oid].startswith('03') for oid in members[0])
    small_ids=set(members[1])
    model=files['3D/3dmodel.model'].decode()
    parsed=E.fromstring(model)
    coupon=next(i for i in parsed.findall(f'{{{NS}}}build/{{{NS}}}item')
                if names[i.get('objectid')]=='00-fit-coupon')
    bbox=next(o['bbox'] for o in json.loads(files['Metadata/plate_2.json'])['bbox_objects']
              if o['name']=='00-fit-coupon')
    offset=float(coupon.get('transform').split()[9])-(bbox[0]+bbox[2])/2
    assert abs(offset-216)<.001,offset
    offset=216.0
    def move_item(match):
        item=match.group(0)
        oid=re.search(r'objectid="([^"]+)"',item).group(1)
        raw=re.search(r'transform="([^"]+)"',item).group(1)
        values=raw.split();values[9]=format(float(values[9])+(-offset if oid in small_ids else offset),'.12g')
        return item.replace('transform="'+raw+'"','transform="'+' '.join(values)+'"')
    model=re.sub(r'<item\b[^>]*\/>',move_item,model)
    files['3D/3dmodel.model']=model.encode()
    def rename(name):
        return re.sub(r'(plate(?:_no_light)?_|top_|pick_)([12])(?=[_.])',
                      lambda m:m.group(1)+str(3-int(m.group(2))),name)
    for p in plates:config.remove(p)
    for new_index,p in enumerate(reversed(plates),1):
        for m in p.findall('metadata'):
            key=m.get('key')
            if key=='plater_id':m.set('value',str(new_index))
            elif key=='plater_name':m.set('value','Small parts first' if new_index==1 else 'Hooks second')
            elif key.endswith('_file'):m.set('value',rename(m.get('value')))
        config.insert(len(config)-1,p)
    files['Metadata/model_settings.config']=E.tostring(config,encoding='utf-8',xml_declaration=True)
    info=E.fromstring(files['Metadata/slice_info.config']);slices=info.findall('plate')
    for p in slices:info.remove(p)
    for new_index,p in enumerate(reversed(slices),1):
        p.find("metadata[@key='index']").set('value',str(new_index));info.append(p)
    files['Metadata/slice_info.config']=E.tostring(info,encoding='utf-8',xml_declaration=True)
    seq=json.loads(files['Metadata/filament_sequence.json'])
    files['Metadata/filament_sequence.json']=json.dumps({rename(k+'.json')[:-5]:v for k,v in seq.items()}).encode()
    swapped={rename(name):data for name,data in files.items()}
    temporary=project.with_suffix('.reordered.3mf')
    with zipfile.ZipFile(temporary,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in swapped.items():z.writestr(name,data)
    temporary.replace(project)
    for i in (1,2):
        for suffix in ('gcode','statistics.json'):
            (OUT/f'plate_{i}.{suffix}').write_bytes(swapped[f'Metadata/plate_{i}.{suffix}'])

def run():
    OUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(SOURCE) as z:
        original = json.loads(z.read('Metadata/project_settings.config'))
    assert original['print_settings_id'] == 'A1 mini PETG Basic - ObXidian Speed'
    assert original['printer_model'] == 'Bambu Lab A1 mini'
    changes = dict(wall_loops='4', sparse_infill_density='30%',
                   sparse_infill_pattern='gyroid', top_shell_layers='6',
                   bottom_shell_layers='6', enable_support='1',
                   support_type='normal(auto)', support_style='snug',
                   support_threshold_angle='45', support_on_build_plate_only='0',
                   support_critical_regions_only='0', bridge_no_support='1',
                   max_bridge_length='8', brim_type='outer_only', brim_width='7',
                   brim_object_gap='0.15', enable_prime_tower='0',
                   curr_bed_type='Textured PEI Plate')
    settings = dict(original, **changes)
    # A preview color only; no filament calibration or motion changes.
    settings['filament_colour'] = ['#181A1C']
    (OUT/'source-settings.json').write_text(json.dumps(original, indent=2))
    (OUT/'project-settings.json').write_text(json.dumps(settings, indent=2))
    # A 3MF's different_settings_to_system can suppress edited values on import.
    # Explicit, fully resolved CLI profiles take precedence over that metadata.
    for kind in ('machine','process','filament'):
        profile=json.loads((BASE/'slicer/A1'/f'{kind}.json').read_text())
        for key in profile.keys() & original.keys():
            if key not in ('name','type','from','instantiation','inherits','version'):
                profile[key]=original[key]
        if kind=='process':
            profile.update(changes)
            profile['name']='Attendance v29 - A1 Mini ObXidian Speed'
            profile['print_settings_id']=profile['name']
        elif kind=='filament':
            user=Path('/Users/ray/Library/Application Support/OrcaSlicer/user/default/filament/A1 mini PETG Basic - ObXidian Speed.json')
            for key,value in json.loads(user.read_text()).items():
                if key not in ('inherits','version','from'):profile[key]=value
            profile['filament_colour']=['#181A1C']
        profile.pop('inherits',None)
        (OUT/f'{kind}.json').write_text(json.dumps(profile,indent=2))
    model = E.Element('model', {'unit':'millimeter', 'xmlns':NS})
    E.SubElement(model, 'metadata', {'name':'Application'}).text='OrcaSlicer-2.5.3'
    resources = E.SubElement(model, 'resources')
    build = E.SubElement(model, 'build')
    config = E.Element('config')
    models = [p for p in sorted((BASE/'stl').glob('*.stl'))
              if p.name[:2] in ('00','03','04','05','06')]
    assert len(models) == 7
    identity = '1 0 0 0 1 0 0 0 1 0 0 0'
    for i,p in enumerate(models):
        part_id,object_id = str(i*2+1),str(i*2+2)
        s=trimesh.load(p)
        obj=E.SubElement(resources,'object',{'id':part_id,'type':'model'})
        mesh=E.SubElement(obj,'mesh'); vertices=E.SubElement(mesh,'vertices')
        for v in s.vertices:
            E.SubElement(vertices,'vertex',dict(zip('xyz',map(str,v))))
        triangles=E.SubElement(mesh,'triangles')
        for f in s.faces:
            E.SubElement(triangles,'triangle',dict(zip(('v1','v2','v3'),map(str,f))))
        obj=E.SubElement(resources,'object',{'id':object_id,'type':'model'})
        E.SubElement(E.SubElement(obj,'components'),'component',{'objectid':part_id,'transform':identity})
        E.SubElement(build,'item',{'objectid':object_id,'transform':identity,'printable':'1'})
        oc=E.SubElement(config,'object',{'id':object_id})
        E.SubElement(oc,'metadata',{'key':'name','value':p.stem})
        E.SubElement(oc,'metadata',{'key':'extruder','value':'1'})
        if p.name.startswith('03'):
            for k,v in dict(wall_loops='6',sparse_infill_density='50%').items():
                E.SubElement(oc,'metadata',{'key':k,'value':v})
        part=E.SubElement(oc,'part',{'id':part_id,'subtype':'normal_part'})
        E.SubElement(part,'metadata',{'key':'name','value':p.stem})
    seed=OUT/'attendance-v29-A1-Speed-input.3mf'
    with zipfile.ZipFile(seed,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',E.tostring(model))
        z.writestr('Metadata/model_settings.config',E.tostring(config))
        z.writestr('Metadata/project_settings.config',json.dumps(settings))
    report=dict(source_project=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                source_preset=original['print_settings_id'],global_overrides=changes,
                hook_overrides={'wall_loops':'6','sparse_infill_density':'50%'},
                models={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in models})
    (OUT/'settings-provenance.json').write_text(json.dumps(report,indent=2))
    cmd=[BIN,'--datadir',str(OUT/'config'),'--debug','2',
         '--load-settings',str(OUT/'machine.json')+';'+str(OUT/'process.json'),
         '--load-filaments',str(OUT/'filament.json'),'--arrange','1',
         '--orient','0','--ensure-on-bed','--slice','0','--export-statistics',
         '--export-3mf','attendance-v29-A1-Mini-Speed.3mf',
         '--export-settings',str(OUT/'resolved-settings.json'),'--outputdir',str(OUT),str(seed)]
    (OUT/'command.json').write_text(json.dumps(cmd,indent=2))
    with (OUT/'slice.log').open('w') as f:
        r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    if r.returncode==0:put_small_parts_first()
    print(json.dumps(dict(exit_code=r.returncode,folder=str(OUT))))
    raise SystemExit(r.returncode)

if __name__=='__main__':run()
