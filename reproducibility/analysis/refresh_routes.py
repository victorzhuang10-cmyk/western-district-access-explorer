import json,urllib.request,urllib.parse,datetime,time
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description='Optional live routes. Outputs may differ from the archived A4 baseline.')
parser.add_argument('--allow-network',action='store_true',required=True)
parser.parse_args()
O=Path(__file__).resolve().parents[1]/'outputs/live_routes'
O.mkdir(parents=True,exist_ok=True)
origin=[114.1347709,22.2855625]
places=[('Hill Road Rest Garden',[114.135278,22.285278]),("Whitty Street Children's Playground",[114.136389,22.286389]),("Sai On Lane Children's Playground",[114.138056,22.286944])]
results=[]
for i,(name,coords) in enumerate(places):
 row={'destination':name,'origin':origin,'destination_coordinates':coords,'retrieved_date':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 for provider in ['LandsD','Valhalla']:
  if provider=='LandsD':
   points=[{'attributes':{'Name':n},'geometry':{'spatialReference':{'latestWkid':4326},'x':c[0],'y':c[1],'z':0}} for n,c in [('Hill Court',origin),(name,coords)]]
   params={'stops':json.dumps({'features':points}),'travelMode':'1','directionsLanguage':'en','directionsLengthUnits':'esriNAUMeters','outSR':'4326','f':'json','returnZ':'true','directionStyleName':'NA Campus'}
   url='https://mapapi.hkmapservice.gov.hk/PedRoute/NAServer/route/solve?'+urllib.parse.urlencode(params)
  else:
   request={'locations':[{'lon':c[0],'lat':c[1]} for c in [origin,coords]],'costing':'pedestrian','costing_options':{'pedestrian':{'walking_speed':3.6}},'units':'kilometers'}
   url='https://valhalla1.openstreetmap.de/route?'+urllib.parse.urlencode({'json':json.dumps(request,separators=(',',':'))})
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ARCH7476 academic route comparison'}),timeout=20) as response:payload=json.load(response)
   (O/f'route-{i}-{provider}.json').write_text(json.dumps(payload,indent=2))
   if provider=='LandsD':
    summary=payload['directions'][0]['summary'];distance=summary['totalLength'];seconds=summary['totalTime']*60
   else:
    summary=payload['trip']['summary'];distance=summary['length']*1000;seconds=summary['time']
   row[provider]={'distance_m':round(distance,1),'time_seconds':round(seconds,1),'minutes':round(seconds/60,2),'source':url.split('?')[0]}
  except Exception as e:row[provider]={'error':type(e).__name__+': '+str(e)}
  print(name,provider,row[provider],flush=True)
  time.sleep(1)
 if all('time_seconds' in row.get(p,{}) for p in ['LandsD','Valhalla']):
  row['time_difference_percent']=round(100*(row['Valhalla']['time_seconds']/row['LandsD']['time_seconds']-1),1)
  row['distance_difference_percent']=round(100*(row['Valhalla']['distance_m']/row['LandsD']['distance_m']-1),1)
 results.append(row)
 (O/'external-routes.json').write_text(json.dumps({'retrieved_date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pace':'Valhalla requested 3.6 km/h; LandsD service profile uses its own time model','validation_status':'Cross-source model comparison only. No observed field times. Neither service applies the A4 local-grade cap.','results':results},indent=2))
