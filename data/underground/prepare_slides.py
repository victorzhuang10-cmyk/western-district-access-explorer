from pathlib import Path
import json,zlib,base64,math
from shapely.geometry import shape,LineString,box
from shapely.ops import unary_union
from pyproj import Transformer
R=Path(__file__).resolve().parents[2];O=R/'output/a4/underground-rerun'
n=json.loads((R/'static/data/walking-network.json').read_text());c=json.loads((R/'static/data/walking-context.json').read_text());a=json.loads((O/'assessment.json').read_text())
r=next(f for f in json.loads((O/'routes.geojson').read_text())['features'] if f['properties']['mode']=='unpaid_passages' and f['properties']['cap_deg']==12 and f['properties']['destination']=='WWFM promenade')
p=Transformer.from_crs(4326,2326,always_xy=True).transform;ox,oy=n['meta']['offset']
def local(v):x,y=p(*v[:2]);return [x-ox,y-oy]
route=[local(v) for v in r['geometry']['coordinates']]
def map_data(bounds,w,h):
    x0,y0,x1,y1=bounds;gbox=box(*bounds);sx=w/(x1-x0);sy=h/(y1-y0)
    def pt(v):return {'x':round((v[0]-x0)*sx,1),'y':round((y1-v[1])*sy,1)}
    def commands(g):
        if g.is_empty:return []
        if g.geom_type=='Polygon':
            out=[]
            for ring in [g.exterior,*g.interiors]:
                v=list(ring.coords);out += [{'moveTo':pt(v[0])}]+[{'lineTo':pt(t)} for t in v[1:]]+[{'close':{}}]
            return out
        if g.geom_type in ['LineString','LinearRing']:
            v=list(g.coords);return [{'moveTo':pt(v[0])}]+[{'lineTo':pt(t)} for t in v[1:]] if len(v)>1 else []
        return sum((commands(t) for t in getattr(g,'geoms',[])),[])
    streets=unary_union([LineString(s).intersection(gbox) for s in c['streets'] if LineString(s).intersects(gbox)]).simplify(3)
    buildings=unary_union([shape(f['geometry']).intersection(gbox) for f in c['buildings'] if shape(f['geometry']).intersects(gbox)]).simplify(2)
    underground=[]
    for e,m in zip(n['edges'],n['edge_meta']):
        if m['location']==2 and e[3] not in [10,18]:
            g=LineString([n['nodes'][i][:2] for i in e[:2]])
            if g.intersects(gbox):underground.append(g.intersection(gbox))
    return {'w':w,'h':h,'scale_px_m':sx,'land':commands(shape(c['land']).intersection(gbox).simplify(1)),
        'streets':commands(streets),'buildings':commands(buildings),'underground':commands(unary_union(underground).simplify(2)),
        'route':commands(LineString(route).intersection(gbox)),
        'markers':[{'marker':s['marker'],'point':pt(local(s['from']))} for s in a['critical_samples']],
        'centre':pt([0,0]),'end':pt(route[-1])}
data={'zoom':map_data([-220,-60,380,340],650,433.3333),'plan':map_data([-200,-100,300,600],280,392),
      'critical':a['critical_samples'],'stairs':a['nearby_stair_source_segments'][:3]}
d=[0]
for u,v in zip(route,route[1:]):d.append(d[-1]+math.dist(u,v))
data['profile']=[{'d':round(t,4),'z':v[2]} for t,v in zip(d,r['geometry']['coordinates'])]
s=json.dumps(data,separators=(',',':'));(O/'support-slides-data.json').write_text(s);(O/'support-slides.deflate.b64').write_text(base64.b64encode(zlib.compress(s.encode(),9)).decode());print('Packed chars',len((O/'support-slides.deflate.b64').read_text()))
