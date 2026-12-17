"""Rebuild the external comparison from the six archived service responses."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
reference=json.loads((ROOT/'expected/external-routes.json').read_text())
rows=[]
for i,original in enumerate(reference['results']):
 row={k:original[k] for k in ['destination','origin','destination_coordinates','retrieved_date']}
 for provider in ['LandsD','Valhalla']:
  payload=json.loads((ROOT/f'data/raw/route-{i}-{provider}.json').read_text())
  if provider=='LandsD':
   s=payload['directions'][0]['summary'];metres=s['totalLength'];seconds=s['totalTime']*60
  else:
   s=payload['trip']['summary'];metres=s['length']*1000;seconds=s['time']
  row[provider]={'distance_m':round(metres,1),'time_seconds':round(seconds,1),'minutes':round(seconds/60,2),'source':original[provider]['source']}
 row['time_difference_percent']=round(100*(row['Valhalla']['time_seconds']/row['LandsD']['time_seconds']-1),1)
 row['distance_difference_percent']=round(100*(row['Valhalla']['distance_m']/row['LandsD']['distance_m']-1),1)
 rows.append(row)
out={**reference,'results':rows}
folder=ROOT/'outputs/a4';folder.mkdir(parents=True,exist_ok=True)
(folder/'external-routes.json').write_text(json.dumps(out,indent=2))
print('Replayed 6 raw service responses, without HTTP calls.')
