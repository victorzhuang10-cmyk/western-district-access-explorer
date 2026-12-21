"""Extend the original browser graph without rebuilding its outdoor geometry.

Join only coincident XYZ vertices (centimetre XY / decimetre Z, as original).
No crossing-at-grade inference, paid areas, train edges, or invented tunnels.
"""
from pathlib import Path
import json, math, hashlib, gzip
from collections import Counter, defaultdict, deque
from pyproj import Transformer

R = Path(__file__).resolve().parents[2]
D = R / 'data/underground'
from prepare_sources import prepare
prepare()
base = json.loads(gzip.decompress((D/'outdoor-base.json.gz').read_bytes()))
raw = json.loads((R/'reproducibility/data/frozen/network.json').read_text())['features']
indoor = json.loads((D/'indoor-network.json').read_text())['features']
ox, oy = base['meta']['offset']
world = Transformer.from_crs(2326,4326,always_xy=True).transform
nodes = base['nodes']; edges = base['edges']
base_edge_count = len(edges)
lookup = {tuple(n[:3]): i for i,n in enumerate(nodes)}
def key(c): return (round(c[0]-ox,2),round(c[1]-oy,2),round(c[2],1))
def node(c):
    k=key(c)
    if k not in lookup:
        lookup[k]=len(nodes);lon,lat=world(*c[:2]);nodes.append([round(c[0]-ox,4),round(c[1]-oy,4),round(c[2],4),round(lon,7),round(lat,7)])
    return lookup[k]
def meta(a, source):
    return {k:a.get(v) for k,v in dict(source_id='OBJECTID',route_id='PedestrianRouteID',
        location='Location',name='AliasNameEN',street='StreetNameEN',terminal='TerminalID',
        barrier='WheelchairBarrier',access_time_id='AccessTimeID',level_source='LevelSource').items()} | {'source':source}

# Recover the original edge provenance without changing an original coordinate.
edge_meta=[None]*len(edges)
index={tuple(e):i for i,e in enumerate(edges)}
restored=set()
for f in raw:
    a=f['attributes']
    if a.get('Enabled')!=1 or a.get('Location')!=1 or a.get('FeatureType') in {8,9,10,13,16,17,18,21}:continue
    for line in f['geometry']['paths']:
        for c in line:
            n=lookup.get(key(c))
            if n is not None and n not in restored:
                nodes[n][:3]=[round(c[0]-ox,4),round(c[1]-oy,4),round(c[2],4)];restored.add(n)
        for c,d in zip(line,line[1:]):
            u,v=lookup.get(key(c)),lookup.get(key(d))
            i=index.get((u,v,a.get('Direction',0),a.get('FeatureType',1)))
            if i is not None:edge_meta[i]=meta(a,'pedestrian-2026-11-16')
assert all(edge_meta), 'Every original segment needs traceable provenance'

# Select indoor components that actually contain a mapped subway or station.
features=[f for f in raw if f['attributes'].get('Enabled')==1 and f['attributes'].get('Location')==2]
by_node=defaultdict(set)
for i,f in enumerate(features):
    for line in f['geometry']['paths']:
        for c in line:by_node[key(c)].add(i)
selected=set();seen=set()
for seed in range(len(features)):
    if seed in seen:continue
    group={seed};queue=deque([seed]);seen.add(seed)
    while queue:
        i=queue.popleft()
        for line in features[i]['geometry']['paths']:
            for c in line:
                for j in by_node[key(c)]-seen:
                    seen.add(j);group.add(j);queue.append(j)
    if any(features[i]['attributes'].get('FeatureType')==4 or features[i]['attributes'].get('TerminalID') for i in group):selected.update(group)
extra=[(features[i],'pedestrian-2026-11-16') for i in sorted(selected)]
extra += [(f,'indoor-'+json.loads((D/'manifest.json').read_text())['retrieved_utc'][:10]) for f in indoor
          if f['attributes'].get('Enabled')==1 and f['attributes'].get('Location')==2
          and f['attributes'].get('TerminalID')]
seen_edges=set(tuple(e) for e in edges);counts=Counter();source_features=set();vertical=0
for f,source in extra:
    a=f['attributes'];typ=a.get('FeatureType');loc=a.get('Location')
    # Lifts are a separate time-based option. Escalators/travelators are not walking links.
    if typ in {8,9,13,16,17,21} or loc==3:continue
    for line in f['geometry']['paths']:
        for c,d in zip(line,line[1:]):
            if math.dist(c,d)<.01:continue
            if math.dist(c[:2],d[:2])<.01 and typ not in {10,18}:continue
            u,v=node(c),node(d);e=(u,v,a.get('Direction',0),typ)
            if e in seen_edges:continue
            seen_edges.add(e);edges.append(list(e));edge_meta.append(meta(a,source));counts[typ]+=1
            source_features.add((source,a['OBJECTID']));vertical+=math.dist(c[:2],d[:2])<.01
base['edge_meta']=edge_meta
base['meta'].update({'revision':'underground-v1','base_edge_count':base_edge_count,
    'indoor_retrieved_utc':json.loads((D/'manifest.json').read_text())['retrieved_utc'],
    'scope':'Original outdoor graph plus enabled unpaid subway-connected indoor links and MTR passages; stairs separately controllable; optional lifts use estimated travel/wait time. Paid areas, trains and escalators excluded.',
    'lift_wait_seconds':45,'lift_vertical_speed_m_s':1,
    'coordinate_precision_m':.0001,
    'provenance':'Original graph topology retained. Source XYZ restored to 0.0001 m storage precision; canonical joins use original 0.01 m XY / 0.1 m Z keys. Additional indoor network retrieval in source manifest. Storage precision is not measurement accuracy.',
    'underground_additions':dict(counts),'added_source_features':len(source_features)})
out=R/'static/data/walking-network.json';out.write_text(json.dumps(base,separators=(',',':')))
report={'base_edges':base_edge_count,'total_edges':len(edges),'added_segments_by_type':dict(counts),
    'added_features':len(source_features),'nodes':len(nodes),'vertical_lift_segments':vertical,
    'subway_features_included':len({m['source_id'] for e,m in zip(edges,edge_meta) if e[3]==4}),
    'paid_edges_included':sum(m['location']==3 for m in edge_meta),
    'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
(D/'build-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
