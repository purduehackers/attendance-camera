"""Plot the measured native BRep cross-section of the assembled v17 left rail."""
from pathlib import Path
import json,sys
sys.path=[p for p in sys.path if Path(p).resolve()!=Path(__file__).resolve().parent]
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
BASE=Path(__file__).resolve().parents[1]/'v17';d=json.loads((BASE/'rail-section.json').read_text())
fig,ax=plt.subplots(figsize=(10,7));fig.patch.set_facecolor('#faf9f6');ax.set_facecolor('#faf9f6')
for k,edges in d['edges'].items():
 pts=[edges[0][0],edges[0][1]];todo=edges[1:]
 while todo:
  i=next(i for i,e in enumerate(todo) if pts[-1] in e);e=todo.pop(i);pts.append(e[1] if e[0]==pts[-1] else e[0])
 ax.add_patch(Polygon(pts,closed=True,facecolor='#394c5b' if k=='01' else '#9ec2cc',edgecolor='#20313f',linewidth=1.8))
ax.annotate('CASE\nContinuous\n45° rail',xy=(4.4,54.7),xytext=(-7,52),fontsize=12,color='#20313f',arrowprops=dict(arrowstyle='-',color='#20313f'))
ax.text(14,57,'SLIDING LID',ha='center',va='center',fontsize=12,color='#20313f')
ax.annotate('0.30 mm clearance\nnormal to the slope',xy=(8.11,56.42),xytext=(13,49),fontsize=12,color='#20313f',arrowprops=dict(arrowstyle='->',color='#20313f'))
ax.text(7,60.3,'GLASS SIDE',ha='center',fontsize=11,color='#51616e')
ax.text(7,44.5,'CASE INTERIOR',ha='center',fontsize=11,color='#51616e')
ax.set(xlim=(-8,23),ylim=(44,62),aspect='equal');ax.axis('off')
fig.suptitle('v17 rail cross-section',fontsize=19,color='#20313f',y=.94)
fig.text(.5,.09,'Section through actual CAD solids at Z = 140 mm  •  Both edges are fully sloped',ha='center',fontsize=10,color='#51616e')
fig.savefig(BASE/'rail-section.png',dpi=160,bbox_inches='tight');plt.close(fig)
