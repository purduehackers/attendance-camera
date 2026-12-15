"""Extract slicer evidence and render actual extrusion paths; never send a print."""
from pathlib import Path
import json,zipfile,re,collections,hashlib,math,xml.etree.ElementTree as ET
import sys
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v24';OUT=BASE/'slicer'
reports=[]
def support_extrusion(code):
    feature='';relative=True;last=0.;total=0.
    for line in code.splitlines():
        if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip()
        elif line.startswith('M83'):relative=True
        elif line.startswith('M82'):relative=False
        elif line.startswith('G92 '):
            m=re.search(r' E([-+\d.]+)',line)
            if m:last=float(m[1])
        elif re.match(r'^G[0123] ',line):
            m=re.search(r' E([-+\d.]+)',line.split(';')[0])
            if m:
                value=float(m[1]);delta=value if relative else value-last;last=value
                if delta>0 and 'Support' in feature and re.search(r' [XY]',line):total+=delta
    return round(total*math.pi*(1.75/2)**2/1000,4)

for folder in sorted(OUT.glob('[0-9][0-9]')):
    key=folder.name
    result=json.loads((folder/'result.json').read_text());assert result['return_code']==0,result
    plate=result['sliced_plates'][0];assert not plate['warning_message'],plate['warning_message']
    archive=next(folder.glob('*.3mf'))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        code=z.read('Metadata/plate_1.gcode').decode()
        # Cache only small rendered previews. G-code remains in its 3MF project.
        for name in ('plate_1.png','top_1.png'):(folder/name).write_bytes(z.read('Metadata/'+name))
        settings=json.loads(z.read('Metadata/project_settings.config'))
        model_config=ET.fromstring(z.read('Metadata/model_settings.config'))
        colors=[]
        for part in model_config.findall('object/part'):
            meta={m.get('key'):m.get('value') for m in part.findall('metadata')}
            colors.append(dict(name=meta.get('name'),filament=int(meta.get('extruder','1'))))
        if key in ('01','02'):
            assert sorted(c['filament'] for c in colors)==[1,2,2],colors
            assert settings['filament_colour']==['#202428','#FFEE00']
            assert len(plate['filaments'])==2 and all(f['main_used_g']>0 for f in plate['filaments'])
    layers=collections.defaultdict(list);xyz=[0.,0.,0.];height=None;feature='';relative_e=True;last_e=0;absolute_xyz=True
    for line in code.splitlines():
        if line.startswith('; Z_HEIGHT:'):height=round(float(line.split(':')[1]),4)
        elif line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip()
        elif line.startswith('M83'):relative_e=True
        elif line.startswith('M82'):relative_e=False
        elif line.startswith('G90'):absolute_xyz=True
        elif line.startswith('G91'):absolute_xyz=False
        elif line.startswith('G92 '):
            vals=dict(re.findall(r'([XYZE])([-+\d.]+)',line))
            if 'E' in vals:last_e=float(vals['E'])
        elif re.match(r'^G[0123] ',line):
            vals={k:float(v) for k,v in re.findall(r'([XYZEFIJK])([-+\d.]+)',line.split(';')[0])}
            dest=[(vals.get(k,xyz[i]) if absolute_xyz else xyz[i]+vals.get(k,0)) for i,k in enumerate('XYZ')]
            delta_e=vals.get('E',0) if relative_e else vals.get('E',last_e)-last_e
            if 'E' in vals:last_e=vals['E']
            if height is not None and delta_e>0 and math.dist(xyz[:2],dest[:2])>0 and feature not in ('Custom','Flush','Undefined'):
                # Plot arcs by their chords; bounds also include each actual arc
                # endpoint. Slicer validates model/build area independently.
                layers[height].append((xyz[:2],dest[:2],feature))
            xyz=dest
    pts=[pt for paths in layers.values() for a,b,f in paths for pt in (a,b)]
    bounds=[min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
    assert bounds[0]>=25 and bounds[1]>=0 and bounds[2]<=325 and bounds[3]<=320,(key,bounds)
    assert max(layers)<=325
    layers_to_show={'01':[.2,2.2,35,90],'02':[.2,.8,1,3.8],'03':[.2,2.4,6,10.6],
                    '04':[.2,15,30,55],'05':[.2,13,25.8],'06':[.2,3,5.8],'07':[.2,4,15,30]}[key]
    fig,axes=plt.subplots(1,len(layers_to_show),figsize=(4*len(layers_to_show),4.5),squeeze=False)
    for ax,target in zip(axes[0],layers_to_show):
        layer=min(layers,key=lambda h:abs(h-target));groups=collections.defaultdict(list)
        for a,b,feature in layers[layer]:
            kind='Support' if 'Support' in feature else ('Brim' if feature=='Brim' else ('Bridge' if feature=='Bridge' else 'Part'))
            groups[kind].append([a,b])
        for kind,segs in groups.items():
            ax.add_collection(LineCollection(segs,linewidths=.35,colors={'Part':'#222c3b','Support':'#2692cc','Brim':'#e6ac24','Bridge':'#b559c6'}[kind]))
        ax.set(xlim=(bounds[0]-3,bounds[2]+3),ylim=(bounds[1]-3,bounds[3]+3),aspect='equal',title=f'Z = {layer:g} mm')
        ax.tick_params(labelsize=7)
    fig.suptitle(f'{key} actual sliced paths • charcoal part / blue supports / yellow brim / purple bridge',fontsize=11)
    fig.tight_layout();fig.savefig(folder/'toolpath-review.png',dpi=160);plt.close(fig)
    report={'part_id':key,'slicer_return_code':0,'warning_message':plate['warning_message'],
       'project':str(archive.relative_to(BASE)),'project_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
       'objects':plate['objects'],'estimated_hours':round(plate['total_predication']/3600,3),
       'estimated_filament_g':round(sum(f['total_used_g'] for f in plate['filaments']),2),
       'extrusion_endpoint_xy_bounds_mm':[round(v,3) for v in bounds],
       'fits_shared_300x320_area':True,'max_toolpath_z_mm':max(layers),
       'support_extrusion_cm3':support_extrusion(code),'model_material_parts':colors,
       'bridge_no_support':settings['bridge_no_support'],'max_bridge_length_mm':settings['max_bridge_length'],
       'support_enabled':settings['enable_support'],'support_type':settings['support_type'],'support_critical_regions_only':settings['support_critical_regions_only'],
       'support_interface_gap_mm':settings['support_top_z_distance'],'brim_width_mm':settings['brim_width'],
       'nozzle_volume_type':settings['nozzle_volume_type'],'filament_map':settings['filament_map'],
       'sliced_with':'Bambu Studio 02.09.01.70 / Bambu Lab H2D Pro 0.4 nozzle / Generic PETG @BBL H2DP',
       'physical_print_tested':False,'preview_note':'Toolpath review plots approximate G2/G3 arcs by chords; machine start/end purges are excluded from bounds.'}
    reports.append(report)
    # Avoid duplicating the large embedded G-code in the versioned deliverables.
    raw=folder/'plate_1.gcode'
    if raw.exists():raw.unlink()
assert len(reports)==7
summary={'revision':'v24','parts':reports,'installed_objects':sum(len(p['objects']) for p in reports),
         'total_estimated_hours':round(sum(p['estimated_hours'] for p in reports),2),
         'total_estimated_filament_g':round(sum(p['estimated_filament_g'] for p in reports),1),
         'physical_fit_or_warp_tested':False,'ready_to_send_to_printer':False,
         'operator_action':'Open projects in Bambu Studio, select/calibrate actual PETG and installed nozzle/plate, review supports, then re-slice.'}
assert summary['installed_objects']==9,summary['installed_objects']
prior=json.loads((ROOT/'cad/v23/slicer-validation.json').read_text())
baseline=[dict(part_id=p['part_id'],support_extrusion_cm3=p['support_extrusion_cm3']) for p in prior['parts']]
old_support=sum(p['support_extrusion_cm3'] for p in baseline)
new_support=sum(p['support_extrusion_cm3'] for p in reports)
summary['support_comparison']={'v23_support_extrusion_cm3':round(old_support,4),'v24_support_extrusion_cm3':round(new_support,4),'reduction_percent':round(100*(old_support-new_support)/old_support,2),'method':'H2D Pro/PETG/0.4/0.20 with unchanged orientations. Carrier and camera-block hidden geometry improved; clamps skip verified short bridges; camera block uses slim automatic trees. Automatic supports remain enabled everywhere.'}
summary['installed_material_bodies']=13
summary['baseline_v23_parts']=baseline
summary['case_max_measured_bridge_gap_mm']=max(x['gap_mm'] for x in json.loads((OUT/'01/bridge-gap-review.json').read_text())['longest_gaps'])
summary['camera_bridge_supports_enabled']=True
summary['freshly_sliced_parts']=['04','05','07']
summary['reused_projects']=json.loads((OUT/'reused-projects.json').read_text())
(BASE/'slicer-validation.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('parts','baseline_v23_parts')},indent=2))
