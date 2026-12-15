"""Compare local geometry/orientations and bridge policy without sending a print."""
from pathlib import Path
import argparse,json,os,subprocess,struct,math,re,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[2]

def support_volume(code):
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

def main():
    p=argparse.ArgumentParser();p.add_argument('part');p.add_argument('--revision',default='v24');p.add_argument('--bridges',action='store_true');p.add_argument('--max-bridge',type=float,default=8);p.add_argument('--tree',action='store_true');p.add_argument('--critical',action='store_true');p.add_argument('--counterbore',default='none');p.add_argument('--rotation',default='z+');a=p.parse_args()
    folder=ROOT/'output/v25/audit'/f'{a.revision}-{a.part}-{a.rotation}-{"tree" if a.tree else "normal"}-{"bridges" if a.bridges else "auto"}'
    if a.bridges:folder=folder.with_name(folder.name+str(a.max_bridge))
    if a.critical:folder=folder.with_name(folder.name+'-critical')
    folder=folder.with_name(folder.name+'-'+a.counterbore)
    folder.mkdir(parents=True,exist_ok=True);base=ROOT/'cad/v24/slicer'
    process=json.loads((base/a.part/'process.json').read_text());process['name']=folder.name
    process['enable_support']='1'
    process.update(support_type='normal(auto)',support_style='snug',support_critical_regions_only='0',counterbore_hole_bridging=a.counterbore)
    if a.bridges:process.update(bridge_no_support='1',max_bridge_length=str(a.max_bridge))
    if a.critical:process.update(support_critical_regions_only='1')
    if a.tree:process.update(support_type='tree(auto)',support_style='tree_slim')
    model=next((ROOT/f'cad/{a.revision}/stl').glob(a.part+'-*'));source=model
    if a.rotation!='z+':
        data=model.read_bytes();n=struct.unpack_from('<I',data,80)[0];tris=[]
        def rot(v):
            x,y,z=v
            return {'z-':(x,-y,-z),'x+':(-z,y,x),'x-':(z,y,-x),'y+':(x,-z,y),'y-':(x,z,-y)}[a.rotation]
        for i in range(n):
            f=struct.unpack_from('<12fH',data,84+50*i);tris.append([rot(f[j:j+3]) for j in (3,6,9)])
        low=[min(v[j] for t in tris for v in t) for j in range(3)]
        data=bytearray(b'Orientation audit only'.ljust(80,b' '))+struct.pack('<I',n)
        for t in tris:
            vs=[tuple(v[j]-low[j] for j in range(3)) for v in t];u=[vs[1][j]-vs[0][j] for j in range(3)];v=[vs[2][j]-vs[0][j] for j in range(3)]
            norm=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);length=math.sqrt(sum(t*t for t in norm))
            data+=struct.pack('<12fH',*(t/length for t in norm),*(x for v in vs for x in v),0)
        model=folder/source.name;model.write_bytes(data)
    (folder/'process.json').write_text(json.dumps(process,indent=2)+'\n')
    app=Path(os.environ['BAMBU_STUDIO_APP']);project=folder/'audit.3mf'
    cmd=[str(app/'Contents/MacOS/BambuStudio'),'--datadir',str(folder/'config'),'--debug','2','--load-settings',str(base/'machine.json')+';'+str(folder/'process.json'),'--load-filaments',str(base/'filament.json'),'--curr-bed-type','Textured PEI Plate','--arrange','1','--ensure-on-bed','--slice','0','--export-3mf',project.name,'--export-settings',str(folder/'resolved-settings.json'),'--outputdir',str(folder),str(model)]
    if a.part=='05':cmd[-1:-1]=['--clone-objects','2']
    (folder/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    with (folder/'slice.log').open('w') as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode==0,folder
    result=json.loads((folder/'result.json').read_text());assert result['return_code']==0;plate=result['sliced_plates'][0]
    with zipfile.ZipFile(project) as z:code=z.read('Metadata/plate_1.gcode').decode()
    report=dict(tag=folder.name,source_mesh=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),project_sha256=hashlib.sha256(project.read_bytes()).hexdigest(),support_cm3=support_volume(code),warnings=plate['warning_message'],estimated_hours=round(plate['total_predication']/3600,3))
    (folder/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
