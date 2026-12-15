"""Split only the internal camera carrier for flat A1 Mini printing.

Coordinates are mm in the original carrier component; its assembly offset is
retained. New joint uses two M3x10 screws, washers and M3 L6 D5 inserts.
"""
from pathlib import Path
import sys,json,hashlib
import adsk.core,adsk.fusion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'v26'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_enclosure import component,box,circles,mmpt,NEW,JOIN,CUT,color
from build_sliding_v13 import hide_sketches

def run(_context: str):
    OUT.mkdir(exist_ok=True);app=adsk.core.Application.get()
    source=ROOT/'v25/attendance-camera-v25.f3d'
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(source)))
    doc.name='Doorframe Camera - split carrier and A1 Mini v26'
    d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent;tm=adsk.fusion.TemporaryBRepManager.get()
    old=next(o for o in root.occurrences if o.component.name.startswith('04 '))
    original=tm.copy(old.component.bRepBodies.item(0));matrix=old.transform2.copy();black=old.component.bRepBodies.item(0).appearance
    oa,a=component(root,'04A Camera mounting spine - PRINT 1',matrix)
    ob,b=component(root,'04B Camera PCB plate - PRINT 1',matrix)
    # Rebuild from simple solids: old side-print feet, diagonal gussets and
    # clipped rim corners are unnecessary when these pieces print separately.
    box(a,'Straight mounting spine',55,-11,113,-6,-2.5,116,NEW)
    box(a,'Rectangular upper shelf',63,-11,105,5,105.5,8,JOIN)
    circles(a,'Original shelf through pilots',[(69,0),(99,0)],4.7,105.4,8.2,CUT)
    circles(b,'Round camera plate',[(84,0)],62,-10,7.5,NEW)
    cameras=[(73.5,-7.15),(73.5,6.35),(94.5,-7.15),(94.5,6.35)]
    circles(b,'Straight PCB standoffs',cameras,6.4,-13.5,7.5,JOIN)
    circles(b,'Original M2 through pilots',cameras,2.9,-13.6,11.2,CUT)
    circles(b,'Original camera-block through pilots',[(58,0),(84,26),(110,0)],4.7,-10.1,7.7,CUT)
    box(b,'Rounded ribbon turn opening',75,-24,105.5,-11.5,-10.1,7.7,CUT,r=2)
    box(a,'Joint foot',61.5,-11,106.5,4,-2.5,3.5,JOIN)
    for x in (62,100):box(a,'Locating tab',x,-11,x+6,-7,-4,1.5,JOIN)
    joints=[(66,-1),(102,-1)]
    circles(a,'New joint M3 clearance',joints,3.6,-4.1,5.2,CUT)
    # Preserve the original M2 seat/pilot; wells give heat-set installation access.
    circles(a,'Unobstructed PCB tool wells',cameras[:1]+cameras[2:3],6.4,-4.1,5.2,CUT)
    circles(b,'M2 insert installation wells',cameras,6.4,-6,3.6,CUT)
    # The channel faces upward during printing instead of forming a long roof.
    # A low through-window lets the ribbon turn from the PCB side onto this face.
    box(a,'Open-back CSI ribbon channel',75,-7.7,93,5.1,-2.6,116.2,CUT)
    box(a,'CSI turn window through spine foot',75,-11.1,93,-7.6,-4.1,12.1,CUT)
    box(b,'Original CSI entry groove',75,-11.1,93,-9.4,-6,3.6,CUT)
    circles(b,'Two new M3 through pilots 4.7 mm',joints,4.7,-10.1,7.7,CUT)
    for x in (62,100):box(b,'Through locating slot 0.25 mm side clearance',x-.25,-11.25,x+6.25,-6.75,-10.1,7.7,CUT)
    for c in (a,b):
        assert c.bRepBodies.count==1 and c.bRepBodies.item(0).isSolid,(c.name,c.bRepBodies.count)
        c.bRepBodies.item(0).name=c.name;color(c,black)
    # Fastener surfaces are compared as native solid regions, not just dimensions.
    checks=[]
    def inter(body,probe):
        q=tm.copy(body);assert tm.booleanOperation(q,tm.copy(probe),adsk.fusion.BooleanTypes.IntersectionBooleanType);return q
    def diffvol(left,right):
        q=tm.copy(left);assert tm.booleanOperation(q,tm.copy(right),adsk.fusion.BooleanTypes.DifferenceBooleanType);return q.volume*1000
    def preserve(name,c,x,y,z0,z1,r):
        p=tm.createCylinderOrCone(mmpt(x,y,z0),r/10,mmpt(x,y,z1),r/10)
        before=inter(original,p);after=inter(c.bRepBodies.item(0),p)
        delta=diffvol(before,after)+diffvol(after,before);assert delta<1e-5,(name,delta)
        checks.append(dict(region=name,symmetric_difference_mm3=delta))
    for x in (69,99):preserve('Original upper shelf M3 seat and bore',a,x,0,105.5,113.5,4)
    for x,y in [(58,0),(84,26),(110,0)]:preserve('Original M3 insert fit and entry plane '+str((x,y)),b,x,y,-10,-2.5,2.5)
    for x,y in cameras:preserve('Original M2 PCB seat and insert bore '+str((x,y)),b,x,y,-13.5,-6,3.2)
    brass=next(o.component.bRepBodies.item(0).appearance for o in root.occurrences if 'M3 insert' in o.component.name)
    steel=next(o.component.bRepBodies.item(0).appearance for o in root.occurrences if o.component.name.startswith('REFERENCE - eleven M3'))
    sites=json.loads((ROOT/'v25/insert-sites.json').read_text())
    for s in sites:
        if s['owner']=='04':s['owner']='04A' if 'Carrier shelf' in s['component'] else '04B'
    for x,y in joints:
        name=f'REFERENCE - Camera carrier joint {x} M3 insert'
        _,c=component(root,name,matrix)
        circles(c,name,[(x,y)],5,-8.5,6,NEW);circles(c,'Thread envelope',[(x,y)],3,-8.6,6.2,CUT);color(c,brass)
        sites.append(dict(component=name,size='M3',owner='04B',entry_mm=[x,y,-27.5],axis='z',direction=-1,length_mm=6,pilot_mm=4.7,outer_diameter_mm=5,product_url='https://www.amazon.com/dp/B0CLKDPN65'))
    _,c=component(root,'REFERENCE - two M3 joint screws',matrix)
    _,cw=component(root,'REFERENCE - two M3 joint washers',matrix)
    for x,y in joints:
        circles(c,'M3x10 joint screw shaft',[(x,y)],3,-8.5,10,NEW)
        circles(c,'M3 socket head',[(x,y)],5.5,1.5,3,JOIN)
        circles(cw,'M3 washer',[(x,y)],7,1,.5,NEW)
        circles(cw,'Washer bore',[(x,y)],3.2,1,.5,CUT)
    color(c,steel);color(cw,steel)
    old.deleteMe();hide_sketches(root)
    (OUT/'insert-sites.json').write_text(json.dumps(sites,indent=2)+'\n')
    for name in ('hardware.json','layout.json','reference-preservation.json','chamfer-validation.json','ribbon-service-budget.json','clean-top-change.json','camera-block-change.json'):
        data=json.loads((ROOT/'v25'/name).read_text())
        if isinstance(data,dict):data['revision']='v26'
        if name=='layout.json':
            data.update(source_archive_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),changed_print_parts=['04A','04B'],
                camera_carrier_print_planes={'04A':'local Y=-11 front down','04B':'local Z=-2.5 back down'},
                camera_ribbon_route='Through low turn window, then up open-back spine channel',connected_service_travel_mm=None)
            data.pop('camera_print_plane_local_x_mm',None)
            data['insert_specifications']['M3']['quantity']=13
            data['inserts']['M3']=13;data['screws']['M3x10']=11
            data['assembly_order'].insert(1,'Fit camera PCB to round plate; engage tabs and bolt plate to spine with two M3x10 plus washers; route CSI through low window and open-back channel')
        if name=='ribbon-service-budget.json':
            data.update(evidence_note='Prior v25 estimates retained for reference only; v26 reroutes ribbon onto rear of spine. Full connector, bend radius and connected withdrawal not revalidated.',connected_service_travel_mm=None,current_route_budget_verified=False)
        if name=='hardware.json':
            data['heat_set_insert_count']=23;data['M3_flat_washers']=13;data['screws']['M3x10_socket']=11
            next(s for s in data['inserts'] if s['thread']=='M3')['quantity']=13
            data['camera_carrier_joint']='Two M3x10 with washers, two M3 L6 D5 inserts, two non-snap locating tabs'
        (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
    report=dict(source_revision='v25',changed_parts=['04A','04B'],protected_regions=checks,original_camera_pose_unchanged=True,original_camera_holes_unchanged=True,new_joint_pilot_mm=4.7,locating_tab_side_clearance_mm=.25,new_M3x10_screws=2,new_M3_inserts=2,old_diagonal_support_roots_removed=True,round_plate_diameter_mm=62,ribbon_channel_open_toward_print_top=True,physical_fit_tested=False)
    (OUT/'split-carrier-change.json').write_text(json.dumps(report,indent=2)+'\n')
    assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(OUT/'v26-working.f3d')))
    print(json.dumps(report))
