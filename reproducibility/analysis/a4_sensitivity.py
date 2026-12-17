"""A4: fixed-origin sensitivity, paired with a 3D least-effort diagnostic."""
import json,math,hashlib,datetime,argparse
from pathlib import Path
import networkx as nx
from shapely.geometry import Point,LineString,mapping
from shapely.strtree import STRtree
from shapely.ops import substring,unary_union,transform
from pyproj import Transformer
R=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--max-segment-m',type=float,default=0,help='Diagnostic only: linearly subdivide already rounded XYZ segments without introducing new heights.')
parser.add_argument('--output-subdir',default='a4')
parser.add_argument('--sampling-only',action='store_true')
args=parser.parse_args()
if args.max_segment_m<0:parser.error('max-segment-m must be non-negative')
O=R/'outputs'/args.output_subdir
O.mkdir(parents=True,exist_ok=True)
raw=json.loads((R/'data/frozen/network.json').read_text())['features']
p=Transformer.from_crs(4326,2326,always_xy=True).transform
q=Transformer.from_crs(2326,4326,always_xy=True).transform
origin=Point(p(114.1347709,22.2855625))
G=nx.DiGraph();mechanical={8,9,10,13,16,17,18,21}
# Source vertex spacing is variable. No 5 m sampling occurs in this A4 model.
# Rounding precedes subdivision; interpolated samples must not be re-rounded.
XY_DECIMALS,Z_DECIMALS=2,1
STAIRS_EXCLUDED=False
MAX_SEGMENT_M=args.max_segment_m
source_intervals=[]
def xyz(c):return(round(c[0],XY_DECIMALS),round(c[1],XY_DECIMALS),round(c[2],Z_DECIMALS))
def pairs(path):
 for c,d in zip(path,path[1:]):
  u,v=xyz(c),xyz(d);length=math.dist(u[:2],v[:2])
  if length<.01:continue
  source_intervals.append(length)
  count=max(1,math.ceil(length/MAX_SEGMENT_M)) if MAX_SEGMENT_M else 1
  vertices=[tuple(u[k]+(v[k]-u[k])*i/count for k in range(3)) for i in range(count+1)]
  yield from zip(vertices,vertices[1:])
for f in raw:
 a=f['attributes']
 if a.get('Enabled')!=1 or a.get('Location')!=1 or a.get('FeatureType') in mechanical:continue
 for path in f['geometry']['paths']:
  for u,v in pairs(path):
   L=math.dist(u[:2],v[:2])
   if L<.01:continue
   dz=abs(v[2]-u[2]);grade=math.degrees(math.atan2(dz,L));L3=math.hypot(L,dz)
   props={'length':L,'length3':L3,'grade':grade,'stairs':a.get('FeatureType') in [12,20]}
   for x,y in ([(u,v)] if a.get('Direction')==1 else [(v,u)] if a.get('Direction')==-1 else [(u,v),(v,u)]):G.add_edge(x,y,**props)
u,v=min(G.edges,key=lambda e:LineString([e[0][:2],e[1][:2]]).distance(origin))
line=LineString([u[:2],v[:2]]);t=line.project(origin)/line.length
start=tuple(u[i]+t*(v[i]-u[i]) for i in range(3));gap=origin.distance(Point(start[:2]));original_grade=G.edges[u,v]['grade']
for a,b in [(u,v),(v,u)]:
 if G.has_edge(a,b):
  props=dict(G.edges[a,b]);G.remove_edge(a,b)
  for x,y in [(a,start),(start,b)]:
   L=math.dist(x[:2],y[:2]);dz=abs(y[2]-x[2])
   if L>.0001:G.add_edge(x,y,**{**props,'length':L,'length3':math.hypot(L,dz)})
# Exact nearest matches, resolving tied geometries by original graph-edge order.
snap_edges=list(G.edges)
snap_lines=[LineString([a[:2],b[:2]]) for a,b in snap_edges]
snap_tree=STRtree(snap_lines)
places=[]
for f in json.loads((R/'data/access-points.geojson').read_text())['features']:
 name=f['properties']['name'];point=Point(p(*f['geometry']['coordinates'][:2]));a,b=snap_edges[int(min(snap_tree.query_nearest(point,all_matches=True)))];hit=LineString([a[:2],b[:2]]);fraction=hit.project(point)/hit.length;z=a[2]+(b[2]-a[2])*fraction
 places.append({'name':name,'coordinates':f['geometry']['coordinates'][:2],'u':a,'v':b,'fraction':fraction,'gap':point.distance(hit),'z':z})
rows=[];scenarios=[];map_scenarios=[];penalty_once=[]
for cap in ([math.degrees(math.atan(1/12))] if args.sampling_only else [math.degrees(math.atan(.08)),math.degrees(math.atan(1/12)),8,15,30]):
 H=nx.subgraph_view(G,filter_edge=lambda a,b:G.edges[a,b]['grade']<=cap+1e-9)
 D,paths=nx.single_source_dijkstra(H,start,weight='length')
 for budget in [300,600]:
  reached=[];seen=set();accepted=[]
  for a,b,d in H.edges(data=True):
   key=tuple(sorted((a,b)))
   if key in seen:continue
   seen.add(key);L=d['length'];ln=LineString([a[:2],b[:2]])
   x=max(0,min(L,budget-gap-D.get(a,math.inf))) if H.has_edge(a,b) else 0
   y=max(0,min(L,budget-gap-D.get(b,math.inf))) if H.has_edge(b,a) else 0
   if x+y>=L:reached.append(ln)
   else:
    if x:reached.append(substring(ln,0,x))
    if y:reached.append(substring(ln,L-y,L))
  network=unary_union(reached)
  for place in places:
   a,b=place['u'],place['v'];dist=math.inf
   if H.has_edge(a,b):dist=min(dist,D.get(a,math.inf)+G.edges[a,b]['length']*place['fraction'])
   if H.has_edge(b,a):dist=min(dist,D.get(b,math.inf)+G.edges[b,a]['length']*(1-place['fraction']))
   total=gap+dist+place['gap'];netgrade=math.degrees(math.atan2(abs(place['z']-start[2]),total)) if math.isfinite(total) else None
   if place['gap']<=40 and total<=budget and netgrade<=30:accepted.append({'name':place['name'],'distance_m':round(total,1),'model_minutes_at_1m_s':round(total/60,2),'destination_snap_m':round(place['gap'],2),'net_grade_deg':round(netgrade,2)})
  rows.append({'local_cap_deg':round(cap,5),'budget_m':budget,'model_minutes':budget/60,'reachable_network_m':round(network.length,1),'candidate_count':len(accepted),'candidates':accepted})
  # Export the geometry used by this exact run, rather than a separate web algorithm.
  routes=[]
  for candidate in accepted:
   place=next(x for x in places if x['name']==candidate['name'])
   a,b=place['u'],place['v'];choices=[]
   if H.has_edge(a,b):choices.append((D.get(a,math.inf)+G.edges[a,b]['length']*place['fraction'],a))
   if H.has_edge(b,a):choices.append((D.get(b,math.inf)+G.edges[b,a]['length']*(1-place['fraction']),b))
   _,target=min(choices)
   fixed=tuple(a[k]+(b[k]-a[k])*place['fraction'] for k in range(3))
   coordinates=[[114.1347709,22.2855625,start[2]],*[list(q(*n[:2]))+[n[2]] for n in paths[target]],list(q(*fixed[:2]))+[fixed[2]],place['coordinates']+[fixed[2]]]
   routes.append({'type':'Feature','properties':candidate,'geometry':{'type':'LineString','coordinates':coordinates}})
  map_scenarios.append({'id':f"a4-{round(cap,5):g}-{budget}",'metrics':rows[-1],'network':{'type':'Feature','properties':{'role':'reachable_network'},'geometry':mapping(transform(q,network))},'routes':{'type':'FeatureCollection','features':routes}})

 # This diagnostic is independent of the hard local cap, so calculate it once.
 if cap != math.degrees(math.atan(.08)):continue
 # Find fixed destinations under LD and LE, using the paper's 3D distance cost
 for place in places:
  if place['name'] not in ['Hill Road Rest Garden',"Whitty Street Children's Playground","Sai On Lane Children's Playground"]:continue
  # Endpoint connections intentionally fixed for comparison, counted in cost.
  options=[]
  for mode in ['LD','LE']:
   def cost(a,b,d):return d['length3']*(10000 if mode=='LE' and (d['grade']>math.degrees(math.atan(.08)) or d['stairs']) else 1)
   D3,P3=nx.single_source_dijkstra(G,start,weight=cost)
   a,b=place['u'],place['v'];choices=[]
   if G.has_edge(a,b):choices.append((D3.get(a,math.inf)+cost(a,b,G.edges[a,b])*place['fraction'],a,place['fraction']))
   if G.has_edge(b,a):choices.append((D3.get(b,math.inf)+cost(b,a,G.edges[b,a])*(1-place['fraction']),b,1-place['fraction']))
   _,target,fraction=min(choices);route=P3[target];L=sum(G.edges[x,y]['length3'] for x,y in zip(route,route[1:]));difficulty=sum(G.edges[x,y]['length3'] for x,y in zip(route,route[1:]) if G.edges[x,y]['grade']>math.degrees(math.atan(.08)) or G.edges[x,y]['stairs'])
   end=G.edges[place['u'],place['v']] if G.has_edge(place['u'],place['v']) else G.edges[place['v'],place['u']]
   L+=end['length3']*fraction
   if end['grade']>math.degrees(math.atan(.08)) or end['stairs']:difficulty+=end['length3']*fraction
   options.append({'mode':mode,'network_3d_m':round(L,1),'difficult_3d_m':round(difficulty,1),'total_with_connections_m':round(L+gap+place['gap'],1)})
  scenarios.append({'destination':place['name'],'routes':options})
 # penalty comparison invariant across caps; run only once
 if cap==math.degrees(math.atan(.08)):penalty_once=scenarios[:];scenarios=[]
result={'run_date':'2026-12-02','origin_wgs84':[114.1347709,22.2855625],'fixed_origin_snap_m':round(gap,2),'fixed_origin_link_grade_deg':round(original_grade,3),'settings':{'overall_net_grade_cap_deg':30,'pace_m_s':1,'source_snapshot':'2026-11-16','length_for_caps':'horizontal EPSG:2326 metres','length_for_LD_LE':'3D Euclidean metres','destination_snap_limit_m':40,'topology':'coincident XYZ vertices; no 0.5m topology repair','scope':'enabled outdoor non-mechanical links; hard-cap test does not exclude stairs separately'},'sensitivity':rows,'least_effort_diagnostic':penalty_once,'limitations':['Hard-cap experiment holds origin and destination snaps fixed across thresholds, unlike the current browser which snaps to eligible links.','LE is an adapted diagnostic with a 10,000 cost multiplier for >8% segments or stairs. It does not reproduce the paper\'s topology correction, 1m subdivision, population model or AAI.','Connections are unsurveyed. Durations assume 1m/s. No timed field walk exists.'],'source_sha256':hashlib.sha256((R/'data/frozen/network.json').read_bytes()).hexdigest()}
(O/'sensitivity.json').write_text(json.dumps(result,indent=2))
for r in rows:print(r['local_cap_deg'],r['budget_m'],r['reachable_network_m'],r['candidate_count'],[x['name'] for x in r['candidates']])
print('LE',json.dumps(penalty_once))

(O/'map-scenarios.json').write_text(json.dumps({'model':'A4 fixed-snap controlled analysis','origin':[114.1347709,22.2855625],'origin_snap_wgs84':list(q(*start[:2])),'origin_snap_m':gap,'sampling':{'source_spacing':'variable published vertices','xy_decimals':XY_DECIMALS,'z_decimals':Z_DECIMALS,'max_segment_m':MAX_SEGMENT_M or None,'stairs_excluded':STAIRS_EXCLUDED,'source_min_segment_m':min(source_intervals),'source_max_segment_m':max(source_intervals)},'scenarios':map_scenarios},separators=(',',':'),allow_nan=False))
features=[]
for scenario in map_scenarios:
 features.append({'type':'Feature','properties':{'scenario':scenario['id'],**scenario['metrics'],'layer':'reachable_network'},'geometry':scenario['network']['geometry']})
 for route in scenario['routes']['features']:
  features.append({**route,'properties':{**route['properties'],'scenario':scenario['id'],'layer':'candidate_route'}})
(O/'reachability.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},separators=(',',':'),allow_nan=False))
