"""Render actual model meshes and support extrusion paths for v23/v24."""
from pathlib import Path
import sys,json,zipfile,re,struct
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection,Line3DCollection
ROOT=Path(__file__).resolve().parents[2]
fig=plt.figure(figsize=(14,10),facecolor='#f7f6f0')
for row,revision in enumerate(('v23','v24')):
    base=ROOT/'cad'/revision;reports={p['part_id']:p for p in json.loads((base/'slicer-validation.json').read_text())['parts']}
    for column,(key,label) in enumerate([('04','Camera carrier'),('05','Both clamps'),('07','Camera block')]):
        ax=fig.add_subplot(2,3,row*3+column+1,projection='3d',computed_zorder=False);ax.set_facecolor('#f7f6f0')
        report=reports[key];folder=base/'slicer'/key;objects=json.loads((folder/'result.json').read_text())['sliced_plates'][0]['objects']
        data=next((base/'stl').glob(key+'-*')).read_bytes();n=struct.unpack_from('<I',data,80)[0]
        tris=np.array([struct.unpack_from('<12fH',data,84+50*i)[3:12] for i in range(n)]).reshape(-1,3,3);low=tris.min(axis=(0,1));bounds=[]
        for obj in objects:
            b=obj['bbox'];t=tris+np.array([b['x'],b['y'],0])-low;bounds.extend([t.min(axis=(0,1)),t.max(axis=(0,1))])
            ax.add_collection3d(Poly3DCollection(t,facecolors='#859493',edgecolors='#64716f',linewidths=.06,alpha=.1,zorder=1))
        with zipfile.ZipFile(base/report['project']) as z:code=z.read('Metadata/plate_1.gcode').decode()
        pos=[0.,0.,0.];feature='';height=None;segments=[]
        for line in code.splitlines():
            if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip()
            elif line.startswith('; Z_HEIGHT:'):height=float(line.split(':')[1])
            elif re.match(r'^G[0123] ',line):
                vals={k:float(v) for k,v in re.findall(r'([XYZE])([-+\d.]+)',line.split(';')[0])};dest=[vals.get(k,pos[i]) for i,k in enumerate('XYZ')]
                if height is not None and 'Support' in feature and vals.get('E',0)>0 and ('X' in vals or 'Y' in vals):segments.append([pos[:],dest[:]])
                pos=dest
        ax.add_collection3d(Line3DCollection(segments,colors='#007fb6',linewidths=.4,alpha=.85,zorder=5))
        bounds=np.array(bounds);lo=bounds.min(axis=0);hi=bounds.max(axis=0);dims=hi-lo
        ax.set_xlim(lo[0]-4,hi[0]+4);ax.set_ylim(lo[1]-4,hi[1]+4);ax.set_zlim(0,hi[2]+4);ax.set_box_aspect(dims+8);ax.view_init(elev=28,azim=-55);ax.set_axis_off()
        style='trees' if report['support_type'].startswith('tree') else 'normal'
        ax.set_title(f'{label} · {revision}\n{report["support_extrusion_cm3"]:.2f} cm³ · {style}',fontsize=14,color='#203333',fontweight='bold',pad=0)
fig.suptitle('Remaining supports in blue — actual sliced paths',fontsize=21,fontweight='bold',color='#203333',y=.98)
fig.text(.5,.045,'H2D Pro · PETG · 0.4 mm nozzle · 0.20 mm layers · same part orientations',ha='center',fontsize=12,color='#526060')
fig.text(.5,.02,'v24 combines hidden geometry changes with per-part support settings. Automatic supports remain enabled.',ha='center',fontsize=11,color='#526060')
fig.subplots_adjust(left=.01,right=.99,top=.91,bottom=.08,wspace=.01,hspace=.12)
out=ROOT/'cad/v24/support-comparison.png';fig.savefig(out,dpi=160);print(out)
