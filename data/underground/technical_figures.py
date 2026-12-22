"""Frozen external-route overlays, archived difficult-length audit and figures."""
from pathlib import Path
import json, math, hashlib
import networkx as nx
from pyproj import Transformer
from shapely.geometry import Point, LineString, shape
from shapely.ops import substring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon
R=Path(__file__).resolve().parents[2]; O=R/'output/a4/underground-rerun'; P=R/'static/route-study'
O.mkdir(parents=True,exist_ok=True);P.mkdir(parents=True,exist_ok=True)
net=json.loads((R/'static/data/walking-network.json').read_text());ctx=json.loads((R/'static/data/walking-context.json').read_text())
project=Transformer.from_crs(4326,2326,always_xy=True).transform;world=Transformer.from_crs(2326,4326,always_xy=True).transform
ox,oy=net['meta']['offset'];green='#216b58';rust='#b9583c';blue='#397da3';bg='#f5f3e9'
plt.rcParams.update({'font.family':'Arial','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def local(c):x,y=project(*c[:2]);return [x-ox,y-oy]
def context(ax,bounds):
 ax.set_facecolor(bg)
 for f in ctx['buildings']:
  g=shape(f['geometry'])
  if not (g.bounds[2]>=bounds[0] and g.bounds[0]<=bounds[2] and g.bounds[3]>=bounds[1] and g.bounds[1]<=bounds[3]):continue
  for poly in ([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
   if poly.geom_type=='Polygon':ax.add_patch(Polygon(list(poly.exterior.coords),facecolor='#e0e1d8',edgecolor='#c7cec4',lw=.3))
 ax.add_collection(LineCollection(ctx['streets'],colors='#c7cec4',lw=.5));ax.set_xlim(bounds[0],bounds[2]);ax.set_ylim(bounds[1],bounds[3]);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
 ax.scatter(0,0,c=rust,s=50,edgecolors='white',zorder=7);ax.text(.97,.95,'N ↑',ha='right',transform=ax.transAxes,color=green)
def save(fig,name):
 fig.savefig(P/(name+'.png'),dpi=170,facecolor=bg);fig.savefig(P/(name+'.svg'),facecolor=bg);plt.close(fig)
def decode_polyline(s):
 vals=[];i=0;lat=lon=0
 while i<len(s):
  ds=[]
  for _ in range(2):
   shift=result=0
   while True:
    b=ord(s[i])-63;i+=1;result|=(b&31)<<shift;shift+=5
    if b<32:break
   ds.append(~(result>>1) if result&1 else result>>1)
  lat+=ds[0];lon+=ds[1];vals.append([lon/1e6,lat/1e6])
 return vals
external=[];ef=[]
names=['Hill Road Rest Garden',"Whitty Street Children's Playground","Sai On Lane Children's Playground"]
fig,axes=plt.subplots(1,3,figsize=(13,5),facecolor=bg)
for i,name in enumerate(names):
 ld=json.loads((R/f'data/underground/external/route-{i}-LandsD.json').read_text());v=json.loads((R/f'data/underground/external/route-{i}-Valhalla.json').read_text())
 l=ld['directions'][0]['summary'];vs=v['trip']['summary'];L=l['totalLength'];T=l['totalTime']*60;V=vs['length']*1000;VT=vs['time'];assert abs(L-T)<1e-8
 paths=ld['routes']['features'][0]['geometry']['paths'];vp=[decode_polyline(leg['shape']) for leg in v['trip']['legs']]
 row={'destination':name,'frozen_date':'2026-12-02','LandsD':{'distance_m':L,'time_s':T,'effective_m_s':L/T},'Valhalla':{'distance_m':V,'time_s':VT,'effective_m_s':V/VT},'distance_gap_percent':100*(V/L-1),'time_gap_percent':100*(VT/T-1),'both_at_1m_s_minutes':[L/60,V/60],'interpretation':'Provider predictions. The saved LandsD response has seconds numerically equal to metres. Normalising both geometries to 1 m/s removes timing-profile differences, but does not validate either route.'}
 external.append(row);ax=axes[i];allpts=[local(c) for line in paths+vp for c in line];xs,ys=zip(*allpts);bounds=[min(xs)-35,min(ys)-35,max(xs)+35,max(ys)+35];context(ax,bounds)
 for provider,lines,color in [('LandsD',paths,green),('Valhalla',vp,blue)]:
  for line in lines:
   xy=[local(c) for c in line];ax.plot(*zip(*xy),color=color,lw=2,alpha=.85,label=provider if line is lines[0] else None)
  ef.append({'type':'Feature','properties':{'destination':name,'provider':provider},'geometry':{'type':'MultiLineString','coordinates':[[c[:2] for c in line] for line in lines]}})
 ax.set_title(name.replace(" Children's Playground",' playground')+f'\n{L:.1f} m / {V:.0f} m',loc='left',color=green,fontweight='bold',fontsize=10);ax.legend(loc='lower left',fontsize=8)
fig.suptitle('Saved route geometries differ before timing assumptions enter',x=.05,ha='left',color=green,fontweight='bold');fig.tight_layout(rect=[0,.02,1,.91]);save(fig,'external-route-overlay')
(O/'external-comparison.json').write_text(json.dumps(external,indent=2));(O/'external-route-overlay.geojson').write_text(json.dumps({'type':'FeatureCollection','features':ef}))
# Reconstruct the old rounded, outdoor-only LE diagnostic, with source IDs.
raw=json.loads((R/'reproducibility/data/frozen/network.json').read_text())['features'];G=nx.DiGraph();mechanical={8,9,10,13,16,17,18,21};k=math.degrees(math.atan(.08))
for f in raw:
 a=f['attributes']
 if a.get('Enabled')!=1 or a.get('Location')!=1 or a.get('FeatureType') in mechanical:continue
 for line in f['geometry']['paths']:
  for c,d in zip(line,line[1:]):
   u=tuple(round(c[j],2 if j<2 else 1) for j in range(3));v=tuple(round(d[j],2 if j<2 else 1) for j in range(3));L=math.dist(u[:2],v[:2])
   if L<.01:continue
   dz=v[2]-u[2];g=math.degrees(math.atan2(abs(dz),L));props={'L':L,'L3':math.hypot(L,dz),'grade':g,'stairs':a.get('FeatureType') in [12,20],'source_id':a.get('OBJECTID'),'name':a.get('AliasNameEN'),'type':a.get('FeatureType')}
   for x,y in ([(u,v)] if a.get('Direction')==1 else [(v,u)] if a.get('Direction')==-1 else [(u,v),(v,u)]):G.add_edge(x,y,**props)
origin=Point(project(114.1347709,22.2855625));u,v=min(G.edges,key=lambda e:LineString([e[0][:2],e[1][:2]]).distance(origin));ln=LineString([u[:2],v[:2]]);t=ln.project(origin)/ln.length;start=tuple(u[i]+t*(v[i]-u[i]) for i in range(3));gap=origin.distance(Point(start[:2]))
for a,b in [(u,v),(v,u)]:
 if G.has_edge(a,b):
  props=dict(G[a][b]);G.remove_edge(a,b)
  for x,y in [(a,start),(start,b)]:
   L=math.dist(x[:2],y[:2]);dz=y[2]-x[2]
   if L>.0001:G.add_edge(x,y,**{**props,'L':L,'L3':math.hypot(L,dz)})
point=Point(project(114.136389,22.286389));a,b=min(G.edges,key=lambda e:LineString([e[0][:2],e[1][:2]]).distance(point));ln=LineString([a[:2],b[:2]]);f=ln.project(point)/ln.length;target=tuple(a[j]+f*(b[j]-a[j]) for j in range(3));targetgap=ln.distance(point)
legacy=[];lf=[]
for mode in ['LD','LE']:
 def cost(x,y,d):return d['L3']*(10000 if mode=='LE' and (d['grade']>k or d['stairs']) else 1)
 D,paths=nx.single_source_dijkstra(G,start,weight=cost);choices=[]
 if G.has_edge(a,b):choices.append((D.get(a,math.inf)+cost(a,b,G[a][b])*f,a))
 if G.has_edge(b,a):choices.append((D.get(b,math.inf)+cost(b,a,G[b][a])*(1-f),b))
 _,end=min(choices);nodes=paths[end]+[target];segments=[];chain=gap
 for j,(x,y) in enumerate(zip(nodes,nodes[1:])):
  d=G[x][y] if j<len(nodes)-2 else (G[a][b] if G.has_edge(a,b) else G[b][a]);L=math.dist(x[:2],y[:2]);L3=math.dist(x,y);difficult=d['grade']>k or d['stairs'];s={**d,'horizontal_m':L,'length3_m':L3,'signed_rise_m':y[2]-x[2],'difficult':difficult,'chainage_m':chain,'from':[*world(*x[:2]),x[2]],'to':[*world(*y[:2]),y[2]]};segments.append(s);chain+=L
  if difficult:lf.append({'type':'Feature','properties':{q:v for q,v in s.items() if q not in ['from','to']},'geometry':{'type':'LineString','coordinates':[s['from'],s['to']]}})
 total=sum(s['length3_m'] for s in segments)+gap+targetgap;difficult=sum(s['length3_m'] for s in segments if s['difficult']);legacy.append({'mode':mode,'total_with_connections_3d_m':total,'difficult_3d_m':difficult,'stair_horizontal_m':sum(s['horizontal_m'] for s in segments if s['stairs']),'segments':segments})
 if mode=='LD':
  fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1,1.8]},facecolor=bg);xy=[[x[0]-ox,x[1]-oy] for x in nodes];xs,ys=zip(*xy);context(ax,[min(xs)-30,min(ys)-30,max(xs)+30,max(ys)+30]);ax.plot(*zip(*xy),c=green,lw=2);bx.set_facecolor(bg)
  labels=[]
  for s in segments:
   col=rust if s['difficult'] else green;xy=[local(s['from']),local(s['to'])];ax.plot(*zip(*xy),c=col,lw=4 if s['difficult'] else 1.5);bx.plot([s['chainage_m'],s['chainage_m']+s['horizontal_m']],[s['from'][2],s['to'][2]],c=col,lw=3 if s['difficult'] else 1.5)
   if s['difficult'] and s['source_id'] not in labels:labels.append(s['source_id']);ax.annotate(str(s['source_id']),xy[0],xytext=(5,6),textcoords='offset points',fontsize=8,color=rust)
  ax.set_title('Archived direct Whitty route',loc='left',color=green);bx.set_title(f'{difficult:.1f} m classified difficult in 3D',loc='left',color=green);bx.set_xlabel('Horizontal chainage from centre (m)');bx.set_ylabel('Source elevation (m HKPD)');bx.grid(alpha=.2);fig.text(.06,.02,'Orange: source-coded stairs or >8% grade. Rounded historical baseline, distinct from the current source-precision model.',fontsize=9,color=green);fig.tight_layout(rect=[0,.05,1,1]);save(fig,'legacy-whitty-plan-section')
assert round(legacy[0]['difficult_3d_m'],1)==16.5,(legacy[0]['difficult_3d_m'])
assert round(legacy[0]['total_with_connections_3d_m'],1)==285.8
(O/'legacy-whitty-audit.json').write_text(json.dumps({'model':'Archived rounded outdoor LD/LE baseline, not current browser engine','difficult_definition':'Source-coded stairs OR grade > atan(0.08) = 4.5739 degrees','routes':legacy},indent=2));(O/'legacy-difficult-segments.geojson').write_text(json.dumps({'type':'FeatureCollection','features':lf}))
checks=json.loads((O/'technical-checks.json').read_text());front=json.loads((O/'strict-frontier.geojson').read_text())['features'];fig,ax=plt.subplots(figsize=(9,6),facecolor=bg);context(ax,[-105,-55,105,95])
label_positions={1482:(0,-40),1526:(55,5),1553:(-95,-25),1563:(-95,25),1801:(-95,72),1817:(-45,-40),1841:(-10,30),1843:(50,55)}
for f in front:
 xy=[local(c) for c in f['geometry']['coordinates']];a=f['properties'];ax.plot(*zip(*xy),c=rust,lw=4);ax.annotate(str(a['source_id']),xy[0],xytext=label_positions[a['source_id']],fontsize=10,color=rust,arrowprops={'arrowstyle':'-','color':rust,'lw':.7})
ax.set_title('Complete outgoing frontier at the 1:12 benchmark',loc='left',fontweight='bold',color=green);fig.text(.08,.02,'Frontier members collectively separate the origin component. A single member need not block every alternative.',fontsize=9,color=green);fig.tight_layout(rect=[0,.05,1,1]);save(fig,'strict-frontier-map')
for name in ['technical-checks.json','strict-frontier.geojson','route-inventory.geojson','external-comparison.json','external-route-overlay.geojson','legacy-whitty-audit.json','legacy-difficult-segments.geojson']:(P/name).write_bytes((O/name).read_bytes())
print(json.dumps({'external':external,'legacy':[{'mode':r['mode'],'difficult_m':r['difficult_3d_m'],'difficult_source_ids':sorted({s['source_id'] for s in r['segments'] if s['difficult']})} for r in legacy]},indent=2))
