"""Check native v15 assembly, service motions and cable envelopes, then export.

Intentional 0.10 mm compliant-finger interference is reported separately. Service
motions use the compressed land envelope; they do not establish real pull force.
"""
from pathlib import Path
import json,math,hashlib,sys,importlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v15'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import mmpt,V
from validate_v12 import collisions
import v13_geometry
importlib.reload(v13_geometry)
power_path=v13_geometry.power_path
FILES={'01':'01-electronics-case.stl','02':'02-sliding-front-cover.stl','03':'03-pi-keeper.stl',
       '04':'04-camera-carrier.stl','05':'05-doorframe-clamp-print-two.stl',
       '06':'06-pressure-shoe-print-two.stl','07':'07-hemispherical-camera-cover.stl'}

def run(_context: str):
    app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
    assert app.activeDocument.name=='Doorframe Camera - heat-set inserts v15'
    health=[{'name':t.name,'message':t.errorOrWarningMessage} for t in d.timeline if t.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not health,health
    prints=[o for o in root.occurrences if 'PRINT' in o.component.name]
    unique={o.component.name[:2]:o for o in prints}
    assert len(prints)==9 and len(unique)==7
    for o in prints:assert o.component.bRepBodies.count==1 and o.component.bRepBodies.item(0).isSolid,o.name
    raw_hits=collisions(d,list(root.occurrences));intentional=[];unexpected=[];heatset_contacts=[]
    for h in raw_hits:
        pair=sorted([h['one'][:2],h['two'][:2]])
        expected={('01','02'):.0018}.get(tuple(pair))
        heat_owner=next((n for n in (h['one'],h['two']) if 'heat-set inserts' in n),None)
        plastic=next((n[:2] for n in (h['one'],h['two']) if n[:2] in ('01','04','05')),None)
        allowed_heat_pairs={'REFERENCE - keeper heat-set inserts':'01','REFERENCE - camera heat-set inserts':'04','REFERENCE - clamp heat-set inserts':'05'}
        if heat_owner and plastic and allowed_heat_pairs.get(heat_owner)==plastic:heatset_contacts.append(h)
        elif expected is not None and abs(h['volume_cm3']-expected)<1e-7:intentional.append(h)
        else:unexpected.append(h)
    assert not unexpected,unexpected
    assert len(intentional)==1,intentional
    assert len(heatset_contacts)==17,heatset_contacts
    tm=adsk.fusion.TemporaryBRepManager.get()
    items=[(o.component.name,b.name,tm.copy(b)) for o in root.occurrences for b in o.bRepBodies]
    # Temporary BRep boundingBox can remesh curved faces on every access.
    # Cache stationary bodies; translated copies use translated cached bounds.
    bounds_cache={}
    def bounds(b):
        item=bounds_cache.get(id(b))
        if item is not None and item[0] is b:return item[1:]
        bb=b.boundingBox;low=bb.minPoint.asArray();high=bb.maxPoint.asArray()
        bounds_cache[id(b)]=(b,low,high)
        return low,high
    def box(low,high):
        bb=adsk.core.OrientedBoundingBox3D.create(mmpt(*[(a+b)/2 for a,b in zip(low,high)]),V(1,0,0),V(0,1,0),*[(b-a)/10 for a,b in zip(low,high)])
        body=tm.createBox(bb)
        bounds_cache[id(body)]=(body,[v/10 for v in low],[v/10 for v in high])
        return body
    def intersect(a,b):
        aa,az=bounds(a);ba,bz=bounds(b)
        if not all(aa[i]<bz[i]-1e-8 and ba[i]<az[i]-1e-8 for i in range(3)):return 0
        result=tm.copy(a)
        assert tm.booleanOperation(result,tm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return result.volume
    def subtract(a,low,high):
        cutter=box(low,high)
        assert tm.booleanOperation(a,cutter,adsk.fusion.BooleanTypes.DifferenceBooleanType)
        bounds_cache.pop(id(cutter),None);bounds_cache.pop(id(a),None)
    def moved(body,xyz):
        lo,hi=bounds(body);delta=[v/10 for v in xyz]
        b=tm.copy(body);m=adsk.core.Matrix3D.create();m.translation=V(*delta);assert tm.transform(b,m)
        bounds_cache[id(b)]=(b,[v+t for v,t in zip(lo,delta)],[v+t for v,t in zip(hi,delta)])
        return b
    core=tm.copy(next(b for n,_,b in items if n.startswith('02 ')))
    for z in (117,167):
        subtract(core,[7.1,-35.4,z-.1],[7.3,-34.2,z+8.1])
        subtract(core,[206.7,-35.4,z-.1],[206.9,-34.2,z+8.1])
    for x in (96,116.5):subtract(core,[x-.01,-11.2,4.9],[x+1.51,-10.9,13.1])
    motion_results=[]
    def motion(name,moving,stationary,poses):
        failures=[]
        for pose in poses:
            for mn,mb in moving:
                body=moved(mb,pose)
                for sn,_,sb in stationary:
                    v=intersect(body,sb)
                    if v>1e-7:failures.append({'pose_mm':pose,'moving':mn,'fixed':sn,'volume_mm3':v*1000})
                bounds_cache.pop(id(body),None)
            if failures:break
        motion_results.append({'test':name,'positions':len(poses),'interference':failures})
        assert not failures,motion_results[-1]
        (OUT/'motion-validation.json').write_text(json.dumps({'motion_checks':motion_results,'model_builder_sha256':hashlib.sha256((ROOT/'scripts/build_heatsets_v15.py').read_bytes()).hexdigest()},indent=2)+'\n')
    motion('Full upward cover removal; friction lands compressed', [('cover',core)],
           [(n,b,v) for n,b,v in items if not n.startswith('02 ')],[(0,0,z) for z in range(0,251,2)])
    # Remove the cover, keeper and keeper screws before moving the Pi.
    base=[(n,b,v) for n,b,v in items if not n.startswith(('02 ','03 ','REFERENCE - Raspberry','REFERENCE - eleven M3'))]
    pi=[(n,b) for n,_,b in items if n.startswith('REFERENCE - Raspberry')]
    motion('Pi slides off locating pins toward open front',pi,base,[(0,-y,0) for y in range(0,91,2)])
    base=[(n,b,v) for n,b,v in items if not n.startswith(('02 ','03 ','REFERENCE - eleven M3'))]
    keeper=[(n,b) for n,_,b in items if n.startswith('03 ')]
    motion('Keeper removed toward open front',keeper,base,[(0,-y,0) for y in range(0,81,2)])
    battery=[(n,b) for n,_,b in items if n.startswith('REFERENCE - INIU')]
    base=[(n,b,v) for n,b,v in items if not n.startswith(('02 ','REFERENCE - INIU','REFERENCE - 10 mm battery'))]
    motion('Unstrapped battery lifted over stops',battery,base,[(0,0,z) for z in (0,1,2,3,4,5)])
    motion('Battery removed through open front after 5 mm lift',battery,base,[(0,-y,5) for y in range(0,121,2)])
    camera=[(n,b) for n,_,b in items if n.startswith('REFERENCE - Waveshare')]
    base=[(n,b,v) for n,b,v in items if n.startswith(('04 ','REFERENCE - camera heat-set inserts'))]
    motion('Bench assembly: camera PCB onto carrier',camera,base,[(0,0,-z) for z in range(0,51,1)])
    dome=[(n,b) for n,_,b in items if n.startswith('07 ')]
    base=[(n,b,v) for n,b,v in items if n.startswith(('04 ','REFERENCE - Waveshare','REFERENCE - four M2','REFERENCE - camera heat-set inserts'))]
    motion('Bench assembly: dome over lens onto rigid carrier',dome,base,[(0,0,-z) for z in range(0,51,1)])
    module_prefixes=('04 ','07 ','REFERENCE - Waveshare','REFERENCE - four M2','REFERENCE - camera heat-set inserts')
    module=[(n,b) for n,_,b in items if n.startswith(module_prefixes) or (n.startswith('REFERENCE - eleven M3') and b.boundingBox.maxPoint.z<0)]
    base=[(n,b,v) for n,b,v in items if not n.startswith(module_prefixes+('02 ','REFERENCE - eleven M3'))]
    motion('Complete camera module removed down through flush bottom flange',module,base,[(0,0,-z) for z in range(0,161,2)])
    # Moving shoe and knob travel; nominal rubber envelopes are excluded.
    shoe=[(n,b) for n,_,b in items if n.startswith('06 ')]
    base=[(n,b,v) for n,b,v in items if not n.startswith(('06 ','REFERENCE - six 3 mm','REFERENCE - purchased M5'))]
    motion('Pressure shoes retract 3.5 mm',shoe,base,[(0,0,-z/2) for z in range(8)])
    knob=[(n,b) for n,_,b in items if n.startswith('REFERENCE - purchased M5')]
    motion('Purchased M5 studs retract 4 mm',knob,base,[(0,0,-z) for z in range(5)])

    # Check horizontal hanging/removal against the real frame solids, with the
    # shoes/knobs backed off. This is geometry only, not a loaded mount test.
    mount_moving=[]
    for n,bn,b in items:
        if n.startswith(('REFERENCE - A51','REFERENCE - glass')):continue
        dz=-3.5 if n.startswith('06 ') or (n.startswith('REFERENCE - six 3 mm') and 'Pressure shoe' in bn) else (-4 if n.startswith('REFERENCE - purchased M5') else 0)
        mount_moving.append((n,moved(b,(0,0,dz))))
    frame_fixed=[(n,bn,b) for n,bn,b in items if n.startswith(('REFERENCE - A51','REFERENCE - glass'))]
    motion('Released assembly withdraws horizontally from frame',mount_moving,frame_fixed,[(0,-y,0) for y in range(0,121,2)])


    def probe_hits(probes,targets):
        hits=[]
        for name,lo,hi in probes:
            pr=box(lo,hi)
            for cn,bn,body in targets:
                vv=intersect(pr,body)
                if vv>1e-7:hits.append({'probe':name,'component':cn,'body':bn,'volume_mm3':vv*1000})
            bounds_cache.pop(id(pr),None)
        return hits
    finger_probes=[]
    for cx in (25,189):
        for side in (-1,1):
            xx=cx+side*19
            finger_probes.append((f'12 mm fingertip access at X{cx} side {side}',[xx-6,37.5,-66],[xx+6,49.5,-35.5]))
    finger_hits=probe_hits(finger_probes,items);assert not finger_hits,finger_hits
    sites=json.loads((OUT/'insert-sites.json').read_text());insert_checks=[];access_checks=[]
    for site in sites:
        ins=next(b for n,bn,b in items if n==site['reference_component'] and bn==site['label'])
        host_candidates=[b for n,_,b in items if n.startswith(site['owner']+' ')]
        penetration=sum(intersect(ins,b) for b in host_candidates)*1000
        nominal=math.pi/4*(site['outer_diameter_mm']**2-site['pilot_mm']**2)*site['length_mm']
        assert .95*nominal<penetration<1.001*nominal,(site['label'],penetration,nominal)
        # Full 40 mm straight insertion-tip corridor, empty printed parts only.
        # Actual iron handle geometry and hand access remain physical checks.
        axis=1 if site['axis']=='y' else 2
        entry=site['entry_global_mm'];end=entry[:];end[axis]-=site['direction']*40
        rad={'M2':3,'M3':4,'M5':5}[site['size']]
        lo=[min(a,b)-rad for a,b in zip(entry,end)];hi=[max(a,b)+rad for a,b in zip(entry,end)]
        lo[axis]=min(entry[axis],end[axis]);hi[axis]=max(entry[axis],end[axis])
        probe=box(lo,hi);access=sum(intersect(probe,b) for b in host_candidates)*1000
        assert access<.0001,(site['label'],'tool approach',access)
        insert_checks.append({'label':site['label'],'knurl_overlap_mm3':round(penetration,5),'pilot_depth_mm':site['pilot_depth_mm'],'pilot_diameter_mm':site['pilot_mm']})
        access_checks.append({'label':site['label'],'tip_envelope_mm':[rad*2,rad*2,40],'interference_mm3':access})
    stacks=[dict(joint='Six deck/shelf joints',quantity=6,screw='M3 x 8',grip_mm=2.9,thread_engagement_mm=5.1,pilot_tip_space_mm=1.6),
            dict(joint='Pi keeper',quantity=2,screw='M3 x 8',grip_mm=2.3,thread_engagement_mm=5.7,pilot_tip_space_mm=1),
            dict(joint='Dome to carrier',quantity=3,screw='M3 x 8',grip_mm=3.7,thread_engagement_mm=4.3,pilot_tip_space_mm=2.4),
            dict(joint='Camera PCB',quantity=4,screw='M2 x 6',grip_mm=1.2,thread_engagement_mm=4,pilot_tip_space_mm=.7)]
    assert sum(s['quantity'] for s in stacks)==15
    heatset_report={'revision':'v15','insert_count':17,'insert_counts':{'M2':4,'M3':11,'M5':2},'loose_nuts':0,
        'insert_checks':insert_checks,'installation_tip_checks':access_checks,'screw_stacks':stacks,
        'knurl_overlap_is_intentional':True,'melt_flow_simulated':False,'physical_pullout_or_creep_tested':False,
        'note':'Nominal cylindrical knurl envelopes overlap printed pilots; heat installation displaces plastic. CAD overlap is not a pullout-strength test.'}
    (OUT/'heatset-validation.json').write_text(json.dumps(heatset_report,indent=2)+'\n')
    cable_reports=[]
    for exit_z in (105,135,168):
        path=power_path(exit_z)
        probes=[('35 x 16 x 10 mm Pi power overmold',[76.1,14.8,98.2],[111.1,24.8,114.2])]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            # First 2.1 mm lies at the integral cable's battery exit. Bounding
            # boxes otherwise enlarge each sampled segment by 2 mm in all axes.
            if max(a[0],b[0])>85.9 and i<12:continue
            probes.append((f'Power route segment {i}',[min(x,y)-2 for x,y in zip(a,b)],[max(x,y)+2 for x,y in zip(a,b)]))
        hits=probe_hits(probes,items);length=sum(math.dist(a,b) for a,b in zip(path,path[1:]))+42
        cable_reports.append({'assumed_exit_mm':[88,40.9,exit_z],'route_including_35mm_housing_and_7mm_tip_mm':round(length,2),'remaining_of_185mm_mm':round(185-length,2),'interference':hits})
        assert not hits,cable_reports[-1]
        assert length<185,cable_reports[-1]
    path=power_path(135)
    # Camera flex: the groove and turn are validated, not the undocumented CSI
    # connector location/stiffener on the actual board.
    ribbon=[(-17.5,-38),(-17.5,-35.8),(-15,-33.5),(-12.5,-30.5),(-10.8,-28.5),(-10.8,92)]
    rprobes=[]
    for i,(a,b) in enumerate(zip(ribbon,ribbon[1:])):
        n=max(1,math.ceil(math.dist(a,b)/.5))
        for j in range(n):
            p=[a[k]+(b[k]-a[k])*j/n for k in (0,1)];q=[a[k]+(b[k]-a[k])*(j+1)/n for k in (0,1)]
            rprobes.append((f'CSI groove {i}/{j}',[99,min(p[0],q[0])-.175,min(p[1],q[1])-.175],[115,max(p[0],q[0])+.175,max(p[1],q[1])+.175]))
    rhits=probe_hits(rprobes,items);assert not rhits,rhits
    cable={'revision':'v15','route_is_external':False,'supplied_lead_mm':185,'minimum_modeled_centerline_bend_radius_mm':8,
           'cable_envelope_diameter_mm':4,'power_housing_mm':[35,16,10],'route_centerline_mm':path,'exit_height_scenarios':cable_reports,
           'nominal_total_length_mm':cable_reports[1]['route_including_35mm_housing_and_7mm_tip_mm'],'ribbon_groove_interference':rhits,
           'interference':[],'model_builder_sha256':hashlib.sha256((ROOT/'scripts/build_heatsets_v15.py').read_bytes()).hexdigest(),
           'not_verified':['Real cable exit position, overmold and minimum bend radius','Full CSI connector-to-connector route and ribbon length','Physical insertion and friction forces']}
    (OUT/'cable-clearance.json').write_text(json.dumps(cable,indent=2)+'\n')
    camref=next(o for o in root.occurrences if o.component.name.startswith('REFERENCE - Waveshare'))
    direction=[camref.transform2.getCell(i,2) for i in range(3)];assert direction==[0,0,-1]
    pins=[]
    for f in unique['01'].component.bRepBodies.item(0).faces:
        cyl=adsk.core.Cylinder.cast(f.geometry)
        if cyl and abs(cyl.radius*10-1.175)<1e-6:
            b=f.boundingBox;pins.append({'diameter_mm':2.35,'length_mm':round((b.maxPoint.y-b.minPoint.y)*10,6)})
    assert len(pins)==4 and all(p['length_mm']==1.8 for p in pins),pins
    spheres=[]
    for f in unique['07'].component.bRepBodies.item(0).faces:
        ss=adsk.core.Sphere.cast(f.geometry)
        if ss:spheres.append(round(ss.radius*10,6))
    assert 34 in spheres and 31.2 in spheres,spheres
    rim=-58.5;inset=-57.7-rim;cone=inset*math.tan(math.radians(80));assert cone<9.5
    panel=next(b for n,_,b in items if n.startswith('02 '))
    main_thickness=round(intersect(box([97,-38,130],[117,-32,150]),panel)*1000/400,6)
    relief_thickness=round(intersect(box([100,-38,-40],[114,-32,-30]),panel)*1000/140,6)
    assert main_thickness==4 and relief_thickness==2.6,(main_thickness,relief_thickness)
    (OUT/'panel-thickness-check.json').write_text(json.dumps({
        'front_panel_main_thickness_mm':main_thickness,'front_panel_camera_relief_thickness_mm':relief_thickness,
        'method':'Native BRep intersection volume divided by sample area','main_probe_xz_mm':[107,140],
        'camera_probe_xz_mm':[107,-35],'physical_measurement':False},indent=2)+'\n')
    parts=[{'id':key,'name':o.component.name,'file':FILES[key],'quantity':sum(p.component==o.component for p in prints),'volume_cm3':o.component.bRepBodies.item(0).volume} for key,o in sorted(unique.items())]
    frame=next(o for o in root.occurrences if o.component.name.startswith('REFERENCE - A51'))
    faces=[([v*10 for v in f.boundingBox.minPoint.asArray()],[v*10 for v in f.boundingBox.maxPoint.asArray()]) for f in frame.bRepBodies.item(0).faces]
    measured={}
    for key,plane_axis,plane_value,span_axis,span_min in [('A',1,0,2,0),('B',2,51,1,0),('C',1,27,2,51),('D',2,78,1,27),('E',2,0,1,0)]:
        match=[hi[span_axis]-lo[span_axis] for lo,hi in faces if abs(lo[plane_axis]-plane_value)<1e-5 and abs(hi[plane_axis]-plane_value)<1e-5 and abs(lo[span_axis]-span_min)<1e-5]
        assert len(match)==1,(key,match)
        measured[key]=round(match[0],6)
    assert measured=={'A':51,'B':27,'C':27,'D':34,'E':59},measured
    report={'revision':'v15' ,'health_warnings':health,'interference':unexpected,'intentional_friction_contacts':intentional,
            'friction_interference_mm':.1,'friction_force_physically_verified':False,'motion_checks':motion_results,
            'installed_print_count':9,'unique_print_count':7,'parts':parts,'camera_direction':direction,'pi_pin_checks':pins,
            'dome_spherical_radii_mm':spheres,'dome_aperture_diameter_mm':19,'lens_diameter_assumed_mm':16,'lens_radial_clearance_mm':1.5,
            'lens_recess_behind_rim_mm':inset,'housing_optical_opening_mm':30,'housing_bottom_z_mm':-60,'cone_radius_at_housing_bottom_mm':2.3*math.tan(math.radians(80)),'nominal_160deg_cone_radius_at_rim_mm':cone,'lens_optics_physically_verified':False,
            'battery_moved_toward_glass_mm':34.8,'battery_center_y_mm':40.9,'pi_moved_forward_mm':30,
            'frame_mm':measured,'logo_width_mm':{'front':64,'glass_side':80},
            'knob_access_width_mm':52,'knob_radial_clearance_mm':13.5,'finger_access_envelope_mm':[12,12,30.5],'finger_access_probe_count':4,'finger_access_interference':finger_hits,
            'M3x8_sets':11,'M5x30_knobs_and_inserts':2,'M2x6_screws':4,'heat_set_insert_count':17,'loose_nuts':0,'intentional_heatset_contacts':heatset_contacts,'printed_snaps':0,'printed_threads':0,'coupon_files':[],
            'model_builder_sha256':hashlib.sha256((ROOT/'scripts/build_heatsets_v15.py').read_bytes()).hexdigest(),'physical_fit_tested':False,'not_tested':['Loaded clamp retention and PETG creep','Actual glass/trim mounting and door swing','Actual lens dimensions, field of view, and full CSI route','Real friction retention and cable bend compliance']}
    references=json.loads((OUT/'reference-preservation.json').read_text())
    assert len(references)==3 and all(abs(r['original_volume_cm3']-r['final_volume_cm3'])<1e-7 for r in references)
    report['reference_geometry_preserved']=True
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'stl').mkdir(exist_ok=True)
    ex=d.exportManager
    for key,o in sorted(unique.items()):
        opt=ex.createSTLExportOptions(o.component,str(OUT/'stl'/FILES[key]));opt.isBinaryFormat=True
        opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        assert ex.execute(opt)
    assert ex.execute(ex.createSTEPExportOptions(str(OUT/'attendance-camera-v15.step')))
    def view(file,eye,target=(107,15,85)):
        cam=app.activeViewport.camera;cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
        cam.eye=mmpt(*eye);cam.target=mmpt(*target);cam.upVector=V(0,0,1);cam.isSmoothTransition=False;cam.isFitView=True
        app.activeViewport.camera=cam;app.activeViewport.saveAsImageFile(str(OUT/file),1600,1200)
    saved=[(o,o.isLightBulbOn) for o in root.occurrences]
    for o in root.occurrences:
        if o.component.name.startswith(('REFERENCE - A51','REFERENCE - glass')):o.isLightBulbOn=False
    view('assembly.png',(370,-400,220))
    view('glass-side.png',(-240,400,210))
    view('side.png',(500,15,85))
    view('bottom.png',(330,-280,-250),(107,15,30))
    close=app.activeViewport.camera;close.cameraType=adsk.core.CameraTypes.OrthographicCameraType
    close.eye=mmpt(85,110,-100);close.target=mmpt(25,43.5,-44);close.upVector=V(0,0,1)
    close.isFitView=False;close.isSmoothTransition=False;assert close.setExtents(9,7)
    app.activeViewport.camera=close;app.activeViewport.saveAsImageFile(str(OUT/'knob-clearance.png'),1400,1100)
    next(o for o in root.occurrences if o.component.name.startswith('02 ')).isLightBulbOn=False
    view('inside.png',(350,-380,220))
    for o,on in saved:o.isLightBulbOn=on
    view('mounted.png',(400,-280,240))
    assert ex.execute(ex.createFusionArchiveExportOptions(str(OUT/'attendance-camera-v15.f3d')))
    print(json.dumps({'native_checks':'passed','parts':len(parts),'installed_parts':len(prints),'motion_checks':len(motion_results),'cable_nominal_mm':cable['nominal_total_length_mm'],'output':str(OUT)}))
