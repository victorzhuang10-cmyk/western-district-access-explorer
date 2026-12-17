"""Halve a diagnostic subdivision interval; never invent or re-round heights."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
baseline=[r for r in json.loads((ROOT/'outputs/a4/sensitivity.json').read_text())['sensitivity'] if abs(r['local_cap_deg']-4.76364)<.00001]
rows=[]
for interval in [2.5,1.25]:
    folder=f'sampling-{interval:g}m'
    subprocess.run([sys.executable,str(ROOT/'analysis/a4_sensitivity.py'),'--max-segment-m',str(interval),'--output-subdir',folder,'--sampling-only'],check=True,stdout=subprocess.DEVNULL)
    actual=json.loads((ROOT/'outputs'/folder/'sensitivity.json').read_text())['sensitivity']
    # Coincident subdivision vertices can alter graph connectivity at crossings;
    # this is checked rather than assumed invariant.
    comparison=[{'local_cap_deg':a['local_cap_deg'],'budget_m':a['budget_m'],'reachable_network_m':a['reachable_network_m'],'candidate_count':a['candidate_count'],'network_delta_m':round(a['reachable_network_m']-b['reachable_network_m'],3),'candidate_delta':a['candidate_count']-b['candidate_count']} for a,b in zip(actual,baseline)]
    rows.append({'max_segment_m':interval,'results':comparison})
out={'method':'Linearly subdivide rounded original XYZ segments before graph construction; no new measured elevations and no re-rounding. Original vertex spacing is variable, not a fixed 5 m. This tests discretisation, not elevation accuracy.','runs':rows}
(ROOT/'outputs/a4/sampling-check.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out))
