"""Package nine print assemblies, retaining the two aligned multicolor hosts."""
from pathlib import Path
import argparse,hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'cad/v18'
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path.home()/'Downloads');args=parser.parse_args()
 sys.path.insert(0,str(ROOT/'scripts'));from check_artifacts import check_revision
 check_revision('v18');args.output.mkdir(parents=True,exist_ok=True)
 geometry={}
 for key in ('01','02'):
  p=next((BASE/'multicolor').glob(key+'-*.3mf'));geometry[p.name]=p
 for key in ('03','04','05','06','07'):
  p=next((BASE/'stl').glob(key+'-*.stl'))
  for i in range(2 if key in ('05','06') else 1):
   name=p.stem.replace('-print-two','')+(f'-{i+1}' if key in ('05','06') else '')+'.stl';geometry[name]=p
 assert len(geometry)==9
 projects={p.name:p for p in sorted((BASE/'slicer').glob('[0-9][0-9]/*.3mf'))};assert len(projects)==7
 for suffix,files in [('print',geometry),('H2D-Pro-projects',projects)]:
  archive=args.output/f'attendance-camera-v18-{suffix}.zip';files=dict(files);files['READ-BEFORE-PRINTING.md']=BASE/'PRINT-ADMIN-NOTES.md'
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
   for name,path in files.items():z.write(path,name)
  with zipfile.ZipFile(archive) as z:
   assert set(z.namelist())==set(files) and z.testzip() is None
   for name,path in files.items():assert hashlib.sha256(z.read(name)).digest()==hashlib.sha256(path.read_bytes()).digest()
  print(archive)
 notes=args.output/'attendance-camera-v18-print-notes.txt';notes.write_text((BASE/'PRINT-ADMIN-NOTES.md').read_text());print(notes)
 print('Verified nine print assemblies: two aligned black/yellow 3MFs and seven black STL instances; seven printer-specific projects.')
if __name__=='__main__':main()
