"""Export the editable slide charts' numeric series and equivalent scientific figures."""
import json,csv,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=json.loads((ROOT/'outputs/a4/sensitivity.json').read_text())
rows=[r for r in D['sensitivity'] if r['budget_m']==600]
O=ROOT/'outputs/figures';O.mkdir(parents=True,exist_ok=True)
with (O/'slide-02-candidate-series.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['local_cap_deg','budget_m','candidate_facilities']);w.writerows([(r['local_cap_deg'],600,r['candidate_count']) for r in rows])
with (O/'slide-05-path-series.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['local_cap_deg','budget_m','summed_reachable_path_km']);w.writerows([(r['local_cap_deg'],600,r['reachable_network_m']/1000) for r in rows[1:]])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
fig,ax=plt.subplots(figsize=(9,5));values=[r['candidate_count'] for r in rows]
bars=ax.bar(['4.57°','4.76°','8°','15°','30°'],values,color='#4F8A71',width=.55)
ax.bar_label(bars,padding=5);ax.set_ylim(0,4);ax.set_yticks([0,1,2,3,4]);ax.set_xlabel('Maximum sampled local grade');ax.set_ylabel('Candidate facilities within 600 m');ax.set_title('A4 controlled threshold sensitivity');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
fig.text(.12,.015,'1 m/s assumption; fixed snaps; overall net-grade ceiling 30°. Entrances unverified.',fontsize=9)
fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(O/'slide-02-candidate-counts.png',dpi=160,metadata={'Software':'A4 reproducibility capsule'});plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5));values=[r['reachable_network_m']/1000 for r in rows[1:]]
bars=ax.barh(['1:12 benchmark 4.76°','Exploratory 8°','Exploratory 15°','Exploratory 30°'],values,color='#4F8A71',height=.55)
ax.bar_label(bars,labels=[f'{v:.2f}' for v in values],padding=5);ax.set_xlim(0,16);ax.set_xlabel('Summed reachable network length (km)');ax.set_title('A4 route-audit evidence at a 600 m journey budget');ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
fig.text(.12,.015,'Path totals sum network branches. Each journey still has a 600 m limit.',fontsize=9)
fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(O/'slide-05-reachable-paths.png',dpi=160,metadata={'Software':'A4 reproducibility capsule'});plt.close(fig)
print('Exported slide 2 and 5 data series and equivalent PNG figures.')
