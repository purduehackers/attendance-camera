"""Compare every exported slicer mesh to current STLs, including logo alignment."""
from pathlib import Path
import json,zipfile,struct,math,itertools,xml.etree.ElementTree as E
BASE=Path(__file__).resolve().parents[1]/'v26'
N={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def center(vs):return [(min(v[i] for v in vs)+max(v[i] for v in vs))/2 for i in range(3)]
def stl(path):
 data=path.read_bytes();vs=[];n=struct.unpack_from('<I',data,80)[0]
 for i in range(n):
  f=struct.unpack_from('<12fH',data,84+50*i);vs.extend(tuple(f[j:j+3]) for j in (3,6,9))
 return vs,n
def transform(v,raw):
 a=list(map(float,raw.split())) if raw else [1,0,0,0,1,0,0,0,1,0,0,0]
 return tuple(sum(v[j]*a[j*3+i] for j in range(3))+a[9+i] for i in range(3))
reports=[]
for path in sorted((BASE/'slicer').glob('[0-9]*/*.3mf')):
 key=path.parent.name
 with zipfile.ZipFile(path) as z:
  main=E.fromstring(z.read('3D/3dmodel.model'));build=main.find('m:build/m:item',N);obj=main.find("m:resources/m:object[@id='%s']"%build.get('objectid'),N)
  config=E.fromstring(z.read('Metadata/model_settings.config'));parts=config.find('object');names={p.get('id'):next(m.get('value') for m in p.findall('metadata') if m.get('key')=='name') for p in parts.findall('part')}
  expected_keys=[key]+(['F1','F2'] if key=='01' else (['R1','R2'] if key=='02' else []));actual={}
  for component in obj.findall('m:components/m:component',N):
   oid=component.get('objectid')
   part=next(p for p in parts.findall('part') if p.get('id')==oid)
   if part.get('subtype')=='support_blocker':continue
   name=names[oid];pk=name.split('-')[0];assert pk in expected_keys,(key,name)
   sub=E.fromstring(z.read(component.get(P+'path').lstrip('/')));mesh=sub.find("m:resources/m:object[@id='%s']/m:mesh"%oid,N)
   vs=[transform(tuple(float(v.get(a)) for a in 'xyz'),component.get('transform')) for v in mesh.findall('m:vertices/m:vertex',N)]
   tri=len(mesh.findall('m:triangles/m:triangle',N));expected,n=stl(next((BASE/'stl').glob(pk+'-*.stl')));assert tri==n,(key,pk,tri,n)
   ec=center(expected);ac=center(vs);norm=[tuple(v[i]-ec[i] for i in range(3)) for v in expected];grid={}
   for v in norm:grid.setdefault(tuple(math.floor(t/.001) for t in v),[]).append(v)
   for v in vs:
    q=tuple(v[i]-ac[i] for i in range(3));cell=tuple(math.floor(t/.001) for t in q)
    assert any(math.dist(q,w)<.001 for d in itertools.product((-1,0,1),repeat=3) for w in grid.get(tuple(cell[i]+d[i] for i in range(3)),[])),(key,pk,q)
   actual[pk]=(ac,ec)
  assert set(actual)==set(expected_keys)
  for pk,(ac,ec) in actual.items():
   assert math.dist([ac[i]-actual[key][0][i] for i in range(3)],[ec[i]-actual[key][1][i] for i in range(3)])<.001,(key,pk,'relative logo position')
  reports.append(dict(assembly=key,matched_parts=expected_keys,vertex_tolerance_mm=.001,relative_logo_positions_match=True))
assert len(reports)==8
(BASE/'slicer-geometry-validation.json').write_text(json.dumps(reports,indent=2)+'\n');print('All eight slicer projects match current STL geometry and logo positions.')
