"""Generate measured route evidence and native-slide geometry from the same rerun."""
from pathlib import Path
import json, math, zlib, base64, csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon as Patch
from shapely.geometry import shape, LineString, Point, box
from pyproj import Transformer
import networkx as nx

R=Path(__file__).resolve().parents[2];O=R/'output/a4/underground-rerun';P=R/'static/route-study';P.mkdir(exist_ok=True)
net=json.loads((R/'static/data/walking-network.json').read_text());ctx=json.loads((R/'static/data/walking-context.json').read_text())
routes=json.loads((O/'routes.geojson').read_text())['features'];rows=json.loads((O/'promenade-results.json').read_text())['rows']
route=next(f for f in routes if f['properties']['mode']=='unpaid_passages' and f['properties']['cap_deg']==12 and f['properties']['destination']=='WWFM promenade')
p=Transformer.from_crs(4326,2326,always_xy=True).transform;ox,oy=net['meta']['offset']
def local(c):x,y=p(*c[:2]);return [x-ox,y-oy]
xy=[local(c) for c in route['geometry']['coordinates']];line=LineString(xy);steps=route['properties']['steps']
distance=net and rows[0]['snap_gap_m'];chain=[]
for s in steps:
    chain.append(distance);s['chainage_m']=distance;distance+=s['horizontal_m']
steepest=sorted(steps,key=lambda s:s['sample_grade_deg'],reverse=True)
unique=[];seen=set()
for s in steepest:
    if s['source_id'] not in seen:unique.append(s);seen.add(s['source_id'])
critical=unique[:2]
for i,s in enumerate(critical):s['marker']=i+1
# A nearby source-coded stair segment is a survey target, never an inferred tread.
stairs=[];seen=set()
for e,m in zip(net['edges'],net['edge_meta']):
    if e[3] not in [12,20]:continue
    u,v=(net['nodes'][i] for i in e[:2]);g=LineString([u[:2],v[:2]])
    if g.distance(Point(0,0))>150:continue
    k=(m['source'],m['source_id'])
    if k in seen:continue
    seen.add(k);L=math.dist(u[:2],v[:2]);stairs.append({**m,'horizontal_m':L,'rise_m':v[2]-u[2],
        'grade_deg':math.degrees(math.atan2(abs(v[2]-u[2]),max(.0001,L))),
        'distance_from_centre_m':g.distance(Point(0,0)),'from':u[:3],'to':v[:3]})
stairs.sort(key=lambda s:s['distance_from_centre_m'])
G=nx.Graph();G.add_edges_from((e[0],e[1]) for e in net['edges']);comps=list(nx.connected_components(G));base_nodes={n for e in net['edges'][:net['meta']['base_edge_count']] for n in e[:2]}
station_status=[]
for tid,name in [(1810000159,'HKU'),(1810000155,'Sai Ying Pun'),(1810000163,'Kennedy Town')]:
    ids={n for e,m in zip(net['edges'],net['edge_meta']) if m['terminal']==tid for n in e[:2]}
    connected=set().union(*(c for c in comps if c&base_nodes))
    station_status.append({'station':name,'mapped_nodes':len(ids),'nodes_connected_to_outdoor':len(ids&connected),'isolated_nodes':len(ids-connected)})
report={'route':{k:v for k,v in route['properties'].items() if k!='steps'},'critical_samples':critical,
    'nearby_stair_source_segments':stairs,'station_topology':station_status,
    'interpretation':'At 12° and 15°, the nearest tested promenade is reached in 596.03 m / 9.93 min at 1 m/s. Outdoor-only and added-unpaid-network results agree. No coded stairs, underground passages or lifts occur on that chosen route. This does not certify step-free access. At 4.76° and 8°, neither tested promenade is reached within 2000 seconds. Short-sample grades are field-audit targets, not measured footstep slopes.',
    'source_precision_correction':{'old_route_m':656.2212561312489,'new_route_m':route['properties']['distance_m'],'source_id':1507,'old_rounded_grade_deg':14.861608876621553,'source_precision_grade_deg':next(s['sample_grade_deg'] for s in steps if s['source_id']==1507)},
    'field_checks':['Public centre entrance and 7.04 m origin connector','Level survey over the Hill Road and Queen\'s Road West samples','Stair tread/riser, width, landing, handrail and lighting observations','Underpass and unpaid MTR entrance continuity, paid gates, lift operating hours and reliability','Time outward and return walks at an observed participant pace; verify actual promenade entrance and fitness equipment']}
(O/'assessment.json').write_text(json.dumps(report,indent=2));(P/'assessment.json').write_text(json.dumps(report,indent=2));(P/'promenade-results.json').write_text((O/'promenade-results.json').read_text());(P/'routes.geojson').write_text((O/'routes.geojson').read_text())
with (P/'promenade-results.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
green='#216b58';rust='#b9583c';purple='#80608b';grey='#cbd0c6';bg='#f5f3e9'
def map_context(ax,bounds):
    ax.set_facecolor('#dbe9e9');land=shape(ctx['land']).intersection(bounds)
    for poly in ([land] if land.geom_type=='Polygon' else list(land.geoms)):
        ax.add_patch(Patch(list(poly.exterior.coords),facecolor=bg,edgecolor='#a7b5ac',linewidth=.5))
    for f in ctx['buildings']:
        g=shape(f['geometry'])
        if not g.intersects(bounds):continue
        for poly in ([g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))):
            if poly.geom_type=='Polygon':ax.add_patch(Patch(list(poly.exterior.coords),facecolor='#dedfd5',edgecolor='#c2c7bd',linewidth=.2))
    streets=[s for s in ctx['streets'] if LineString(s).intersects(bounds)];ax.add_collection(LineCollection(streets,colors='#c8cdc4',linewidths=.5))
    passages=[]
    for e,m in zip(net['edges'],net['edge_meta']):
        if m['location']==2 and e[3] not in [10,18]:
            a,b=[net['nodes'][i][:2] for i in e[:2]]
            if LineString([a,b]).intersects(bounds):passages.append([a,b])
    ax.add_collection(LineCollection(passages,colors=purple,linewidths=1,linestyles='dashed',alpha=.75))
    ax.plot(*zip(*xy),color='white',lw=5);ax.plot(*zip(*xy),color=green,lw=2.5)
    ax.scatter([0,xy[-1][0]],[0,xy[-1][1]],s=[70,45],c=[rust,'#c78f3d'],edgecolors='white',zorder=8)
    ax.set_xlim(bounds.bounds[0],bounds.bounds[2]);ax.set_ylim(bounds.bounds[1],bounds.bounds[3]);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
    ax.text(.97,.95,'N ↑',transform=ax.transAxes,ha='right',color=green)
    x0=bounds.bounds[0]+20;y0=bounds.bounds[1]+20;ax.plot([x0,x0+100],[y0,y0],c=green,lw=2);ax.text(x0,y0+6,'100 m',fontsize=8,color=green)
fig,axes=plt.subplots(1,2,figsize=(13,6),gridspec_kw={'width_ratios':[1,1]},facecolor=bg)
map_context(axes[0],box(-500,-180,520,650));axes[0].set_title('Plan: centre to the nearest tested promenade',loc='left',fontweight='bold',color=green)
axes[0].annotate('WWFM promenade\n596 m / 9.93 min',xy[-1],xytext=(35,20),textcoords='offset points',fontsize=9,color=green)
map_context(axes[1],box(-80,-60,260,275));axes[1].set_title('Surface samples to verify on site',loc='left',fontweight='bold',color=green)
for s in critical:
    pt=local(s['from']);axes[1].scatter(*pt,s=100,c=rust,edgecolors='white',zorder=10);axes[1].annotate(str(s['marker']),pt,ha='center',va='center',color='white',fontweight='bold',zorder=11)
    axes[1].annotate(f"{s['marker']}. {s['street'] or s['name']}\n{s['sample_grade_deg']:.2f}° over {s['horizontal_m']:.2f} m\nLandsD {s['source_id']}",pt,xytext=(.03,.95 if s['marker']==1 else .75),textcoords='axes fraction',va='top',fontsize=9,color=green,bbox={'boxstyle':'square,pad=.4','fc':bg,'ec':'none','alpha':.95},arrowprops={'arrowstyle':'-','color':rust,'lw':.7})
fig.text(.08,.03,'Green: chosen surface route. Purple: mapped unpaid passages. Markers locate samples, not surveyed hazards. Source: LandsD / OSM.',fontsize=9,color='#526b60');fig.tight_layout(rect=[0,.05,1,1]);fig.savefig(P/'bottleneck-map.png',dpi=180);fig.savefig(P/'bottleneck-map.svg');plt.close(fig)
fig,(a,b)=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[.8,2]},facecolor=bg)
map_context(a,box(-65,-55,240,650));a.set_title('Route plan',loc='left',color=green,fontweight='bold');b.set_title('Measured network-elevation section',loc='left',color=green,fontweight='bold')
zs=[c[2] for c in route['geometry']['coordinates']];ds=[0]
for x,y in zip(xy,xy[1:]):ds.append(ds[-1]+math.dist(x,y))
b.set_facecolor(bg);b.plot(ds,zs,c=green,lw=2)
for s in critical:
    d=s['chainage_m'];b.plot([d,d+s['horizontal_m']],[s['from'][2],s['to'][2]],c=rust,lw=4);b.annotate(str(s['marker']),(d,s['from'][2]),xytext=(0,12),textcoords='offset points',color=rust,fontweight='bold')
b.set_xlabel('Horizontal distance from centre (m)');b.set_ylabel('Elevation (m HKPD)');b.set_xlim(0,route['properties']['distance_m']);b.grid(alpha=.2)
fig.text(.1,.025,'Route has 0 m coded stairs and 0 m unpaid passages. Variable source sampling; no stair treads or surface terrain inferred. Field survey required.',fontsize=9,color='#526b60');fig.tight_layout(rect=[0,.05,1,1]);fig.savefig(P/'route-plan-section.png',dpi=180);fig.savefig(P/'route-plan-section.svg');plt.close(fig)

# Editable drawing commands, on the existing Object Card's 730 x 375 frame.
W,H=730,375;scale=H/970;left=-1000;top=520;bounds=box(left,top-H/scale,left+W/scale,top)
def pt(x,y):return {'x':round((x-left)*scale,2),'y':round((top-y)*scale,2)}
def commands(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':
        out=[]
        for ring in [g.exterior,*g.interiors]:
            c=list(ring.coords);out += [{'moveTo':pt(*c[0][:2])}]+[{'lineTo':pt(*a[:2])} for a in c[1:]]+[{'close':{}}]
        return out
    if g.geom_type in ['LineString','LinearRing']:
        c=list(g.coords);return [{'moveTo':pt(*c[0][:2])}]+[{'lineTo':pt(*a[:2])} for a in c[1:]] if len(c)>1 else []
    return sum((commands(a) for a in getattr(g,'geoms',[])),[])
layers={'land':commands(shape(ctx['land']).intersection(bounds).simplify(.5)),'streets':sum((commands(LineString(s).intersection(bounds).simplify(1)) for s in ctx['streets'] if LineString(s).intersects(bounds)),[])}
layers['subways']=[];layers['stations']=[]
for e,m in zip(net['edges'],net['edge_meta']):
    if m['location']!=2 or e[3] in [10,18]:continue
    g=LineString([net['nodes'][i][:2] for i in e[:2]])
    if g.intersects(bounds):layers['subways' if e[3]==4 else 'stations']+=commands(g.intersection(bounds))
markers={'centre':pt(0,0)}
for group,keyname in [('WWFM promenade','wwfm'),('Belcher Bay Promenade','belcher')]:
    f=next(f for f in routes if f['properties']['mode']=='unpaid_passages' and f['properties']['cap_deg']==12 and f['properties']['destination']==group);c=[local(v) for v in f['geometry']['coordinates']];layers[keyname]=commands(LineString(c).intersection(bounds));markers[keyname]=pt(*c[-1])
for s in critical:markers['critical'+str(s['marker'])]=pt(*local(s['from']))
data={'width':W,'height':H,'layers':layers,'markers':markers,'scale_px_m':scale,'assessment':report}
(O/'slide-data.json').write_text(json.dumps(data,separators=(',',':')));(O/'slide-data.deflate.b64').write_text(base64.b64encode(zlib.compress(json.dumps(data,separators=(',',':')).encode(),9)).decode())
print(json.dumps({'route':report['route'],'critical':[{k:s[k] for k in ['source_id','street','horizontal_m','rise_m','sample_grade_deg','chainage_m']} for s in critical], 'nearby_stair_features':len(stairs),'nearest_stairs':stairs[:3],'station_topology':station_status},indent=2))
