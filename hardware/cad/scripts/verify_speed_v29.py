"""Validate the packed A1 speed project against geometry and saved calibration."""
from pathlib import Path
import importlib.util, json, zipfile, hashlib, xml.etree.ElementTree as E
import numpy as np
import trimesh
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'cad/v29'
OUT=BASE/'slicer/A1-Speed'
N={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def transform(v,raw):
    a=np.array(list(map(float,raw.split())))
    return v@a[:9].reshape(3,3)+a[9:]
def metadata(e):return {m.get('key'):m.get('value') for m in e.findall('metadata')}
def normalize(x):return [str(v) for v in x] if isinstance(x,list) else [str(x)]

def run():
    project=OUT/'attendance-v29-A1-Mini-Speed.3mf'
    original=json.loads((OUT/'source-settings.json').read_text())
    expected_changes=json.loads((OUT/'settings-provenance.json').read_text())['global_overrides']
    report={'project_sha256':digest(project),'parts':[],'plates':[]}
    with zipfile.ZipFile(project) as z:
        assert z.testzip() is None
        settings=json.loads(z.read('Metadata/project_settings.config'))
        for k,v in expected_changes.items():assert normalize(settings[k])==normalize(v),(k,settings[k],v)
        keys=[k for k in original if ('speed' in k or 'acceleration' in k) and k in settings]
        keys += ['layer_height','filament_settings_id','filament_flow_ratio','pressure_advance',
                 'enable_pressure_advance','nozzle_temperature','nozzle_temperature_initial_layer',
                 'textured_plate_temp','filament_retraction_length','filament_wipe_distance',
                 'fan_max_speed','slow_down_layer_time','xy_hole_compensation','xy_contour_compensation']
        for k in keys:assert normalize(settings[k])==normalize(original[k]),(k,settings[k],original[k])
        report['user_setting_matches']={k:settings[k] for k in sorted(set(keys))}
        model=E.fromstring(z.read('3D/3dmodel.model'))
        config=E.fromstring(z.read('Metadata/model_settings.config'))
        names={}
        for item in model.findall('m:build/m:item',N):
            oid=item.get('objectid');obj=model.find(f"m:resources/m:object[@id='{oid}']",N)
            oc=config.find(f"object[@id='{oid}']");om=metadata(oc);name=om['name'];names[oid]=name
            if name.startswith('03'):assert om['wall_loops']=='6' and om['sparse_infill_density']=='50%'
            components=obj.findall('m:components/m:component',N);assert len(components)==1
            c=components[0];pid=c.get('objectid');part=oc.find(f"part[@id='{pid}']")
            assert part.get('subtype')=='normal_part'
            sub=E.fromstring(z.read(c.get(P+'path').lstrip('/')))
            mesh=sub.find(f"m:resources/m:object[@id='{pid}']/m:mesh",N)
            v=np.array([[float(x.get(a)) for a in 'xyz'] for x in mesh.findall('m:vertices/m:vertex',N)])
            v=transform(v,c.get('transform'))
            source=BASE/'stl'/f'{name}.stl';s=trimesh.load(source)
            assert len(mesh.findall('m:triangles/m:triangle',N))==len(s.faces)
            delta=cKDTree(s.vertices-s.bounds.mean(axis=0)).query(v-(v.min(axis=0)+v.max(axis=0))/2)[0].max()
            assert delta<.001,(name,delta)
            world=transform(v,item.get('transform'))
            assert abs(world[:,2].min())<.001 and abs(np.ptp(world[:,2])-s.extents[2])<.001
            report['parts'].append(dict(name=name,stl_sha256=digest(source),max_vertex_delta_mm=float(delta)))
        assert set(names.values())=={p.stem for p in (BASE/'stl').glob('*.stl') if p.name[:2] in ('00','03','04','05','06')}
        plate_names=[]
        for plate in config.findall('plate'):
            md=metadata(plate)
            listed=[names[metadata(i)['object_id']] for i in plate.findall('model_instance')]
            assert listed
            plate_names.append(listed)
            assert z.read(md['gcode_file'])==(OUT/Path(md['gcode_file']).name).read_bytes()
        assert len(plate_names)==2
        assert set(plate_names[0])=={'06-camera-pod','05-camera-cap','00-fit-coupon','04-pressure-shoe-1','04-pressure-shoe-2'}
        assert set(plate_names[1])=={'03-clamp-1','03-clamp-2'}
    spec=importlib.util.spec_from_file_location('review29',ROOT/'cad/scripts/review_magnetic_v29.py')
    review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)
    for i,names in enumerate(plate_names,1):
        gcode=OUT/f'plate_{i}.gcode';segs=review.paths(gcode.read_text())
        points=np.array([p for a,b,f,e in segs for p in (a,b)])
        assert points[:,:2].min()>=0 and points[:,:2].max()<=180
        stats=json.loads((OUT/f'plate_{i}.statistics.json').read_text())['summary']
        report['plates'].append(dict(plate=i,parts=names,seconds=stats['time'],filament_g=stats['weight'],
            support_g=sum(v['weight'] for k,v in stats['features'].items() if 'support' in k.lower()),
            extrusion_bounds_mm=[points.min(axis=0).tolist(),points.max(axis=0).tolist()],gcode_sha256=digest(gcode)))
    report['passed']=True
    report['physical_print_tested']=False
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({'passed':True,'matched_user_settings':len(report['user_setting_matches']),'plates':report['plates']},indent=2))

if __name__=='__main__':run()
