"""Isolated OrcaSlicer CLI audit; never sends jobs or changes GUI presets."""
from pathlib import Path
import json,sys,subprocess,zipfile,xml.etree.ElementTree as E,hashlib,argparse
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v28';OUT=BASE/'slicer'
BIN='/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer'
def load(p):return json.loads(p.read_text())
def prepare():
 OUT.mkdir(exist_ok=True)
 for printer,source in [('H2D','v23'),('A1','v26')]:
  d=OUT/printer;d.mkdir(exist_ok=True)
  machine=load(ROOT/f'cad/{source}/slicer/machine.json')
  machine['curr_bed_type']='Textured PEI Plate'
  process=load(ROOT/f'cad/{source}/slicer/process.json')
  filament=load(ROOT/f'cad/{source}/slicer/filament.json')
  process.update(name=f'Attendance v28 {printer} PETG 0.20',wall_loops='4',sparse_infill_density='30%',sparse_infill_pattern='gyroid',top_shell_layers='6',bottom_shell_layers='6',brim_type='outer_only',brim_width='7',brim_object_gap='0.15',enable_support='1',support_type='normal(auto)',support_style='snug',support_threshold_angle='45',support_on_build_plate_only='0',support_critical_regions_only='0',bridge_no_support='1',max_bridge_length='8',enable_prime_tower='0')
  for k,v in dict(outer_wall_speed='50',inner_wall_speed='80',sparse_infill_speed='100',internal_solid_infill_speed='100',top_surface_speed='40',bridge_speed='25',initial_layer_speed='25',initial_layer_infill_speed='35').items():process[k]=[v]*len(process[k]) if isinstance(process.get(k),list) else v
  # Existing conservative material settings; no uncalibrated HF speed increase.
  filament['filament_colour']=['#181A1C']*len(filament.get('filament_colour',['']))
  for n,obj in [('machine',machine),('process',process),('filament',filament)]:
   (d/f'{n}.json').write_text(json.dumps(obj,indent=2))
  yellow=dict(filament);yellow['name']='Attendance v28 yellow PETG';yellow['filament_colour']=['#FFD500']*len(filament.get('filament_colour',['']))
  (d/'yellow.json').write_text(json.dumps(yellow,indent=2))
 # Generate a true aligned multicolor assembly from the source solids.
 import cadquery as cq
 ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
 root=E.Element('model',{'unit':'millimeter','xmlns':ns});resources=E.SubElement(root,'resources')
 cfg=E.Element('config');objcfg=E.SubElement(cfg,'object',{'id':'4'})
 E.SubElement(objcfg,'metadata',{'key':'name','value':'v28 magnetic cover black and yellow'})
 E.SubElement(objcfg,'metadata',{'key':'extruder','value':'1'})
 for i,name in enumerate(['02-magnetic-cover','F1-yellow-logo','F2-yellow-logo'],1):
  s=cq.Shape.importBrep(str(BASE/'parts'/f'{name}.brep')).rotate((0,0,0),(1,0,0),90).translate((0,93,60))
  vertices,triangles=s.tessellate(.035,.1)
  obj=E.SubElement(resources,'object',{'id':str(i),'type':'model','name':name});mesh=E.SubElement(obj,'mesh');vs=E.SubElement(mesh,'vertices');ts=E.SubElement(mesh,'triangles')
  for v in vertices:E.SubElement(vs,'vertex',{'x':str(v.x),'y':str(v.y),'z':str(v.z)})
  for t in triangles:E.SubElement(ts,'triangle',{f'v{j+1}':str(v) for j,v in enumerate(t)})
  part=E.SubElement(objcfg,'part',{'id':str(i),'subtype':'normal_part'})
  E.SubElement(part,'metadata',{'key':'name','value':name});E.SubElement(part,'metadata',{'key':'extruder','value':str(1 if i==1 else 2)})
  # Corrected aligned yellow STLs accompany the project for other slicers.
  if i>1:s.exportStl(str(BASE/'stl'/f'{name}.stl'),tolerance=.035,angularTolerance=.1)
 a=E.SubElement(resources,'object',{'id':'4','type':'model'});comps=E.SubElement(a,'components')
 for i in (1,2,3):E.SubElement(comps,'component',{'objectid':str(i)})
 E.SubElement(E.SubElement(root,'build'),'item',{'objectid':'4'})
 (BASE/'multicolor').mkdir(exist_ok=True)
 with zipfile.ZipFile(BASE/'multicolor/02-cover-black-yellow.3mf','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(root));z.writestr('Metadata/model_settings.config',E.tostring(cfg))
def slice_part(key):
 printer='H2D' if key in ('01','02') else 'A1';profile=OUT/printer;folder=OUT/key;folder.mkdir(exist_ok=True)
 process=load(profile/'process.json')
 if key=='03':process.update(wall_loops='6',sparse_infill_density='50%')
 if key=='02':process.update(enable_prime_tower='1',prime_tower_width='30',wipe_tower_x=['280'],wipe_tower_y=['40'])
 (folder/'process.json').write_text(json.dumps(process,indent=2))
 models=[str(p) for p in sorted((BASE/'stl').glob(key+'-*.stl'))]
 if key=='02':models=[str(BASE/'multicolor/02-cover-black-yellow.3mf')]
 filaments=str(profile/'filament.json')+(';'+str(profile/'yellow.json') if key=='02' else '')
 cmd=[BIN,'--datadir',str(folder/'config'),'--debug','2','--load-settings',str(profile/'machine.json')+';'+str(folder/'process.json'),'--load-filaments',filaments,'--arrange','1','--orient','0','--ensure-on-bed','--slice','0','--export-statistics','--export-3mf',f'attendance-v28-{key}-{printer}.3mf','--export-settings',str(folder/'resolved-settings.json'),'--outputdir',str(folder)]+models
 (folder/'command.json').write_text(json.dumps(cmd,indent=2))
 with (folder/'slice.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 print(json.dumps(dict(part=key,exit_code=r.returncode,folder=str(folder))),flush=True)
 sys.exit(r.returncode)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--prepare',action='store_true');a.add_argument('--part');o=a.parse_args()
 if o.prepare:prepare()
 if o.part:slice_part(o.part)
