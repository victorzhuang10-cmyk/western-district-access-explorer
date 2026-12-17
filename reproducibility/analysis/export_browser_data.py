"""Export frozen outdoor network/context for browser-local routing (no service key)."""
from pathlib import Path
import json, math
from pyproj import Transformer
from shapely.geometry import Point, Polygon, LineString, box, mapping
from shapely.ops import transform, polygonize, unary_union
from shapely import make_valid, set_precision
R=Path(__file__).resolve().parents[1]
O=R/'outputs/maps/data'
O.mkdir(parents=True,exist_ok=True)
p=Transformer.from_crs(4326,2326,always_xy=True).transform
q=Transformer.from_crs(2326,4326,always_xy=True).transform
ox,oy=p(114.1347709,22.2855625)
def local(c):return [round(c[0]-ox,2),round(c[1]-oy,2),round(c[2],1)]
raw=json.loads((R/'data/frozen/network.json').read_text())['features']
nodes=[];lookup={};edges=[];seen=set()
for f in raw:
 a=f['attributes']
 if a.get('Enabled')!=1 or a.get('Location')!=1 or a.get('FeatureType') in [8,9,10,13,16,17,18,21]:continue
 for path in f['geometry']['paths']:
  for u,v in zip(path,path[1:]):
   if math.dist(u[:2],v[:2])<.01:continue
   ids=[]
   for c in (u,v):
    key=tuple(local(c))
    if key not in lookup:
     lookup[key]=len(nodes);lon,lat=q(c[0],c[1]);nodes.append([*key,round(lon,7),round(lat,7)])
    ids.append(lookup[key])
   edge=(*ids,a.get('Direction',0),a.get('FeatureType',1))
   if edge not in seen:edges.append(edge);seen.add(edge)
extent=transform(p,box(114.110,22.265,114.160,22.300));coast=[];buildings=[];streets=[]
for f in json.loads((R/'data/frozen/osm.json').read_text())['elements']:
 coords=[p(c['lon'],c['lat']) for c in f.get('geometry',[])];tags=f.get('tags',{})
 if len(coords)<2:continue
 if tags.get('natural')=='coastline':coast.append(LineString(coords).intersection(extent))
 if 'highway' in tags:streets.append([[round(x-ox,2),round(y-oy,2)] for x,y in coords])
 if 'building' in tags and len(coords)>=4 and coords[0]==coords[-1]:
  g=make_valid(Polygon(coords))
  if g.is_empty:continue
  try:height=float(str(tags.get('height','')).replace('m','').strip())
  except ValueError:
   try:height=float(tags.get('building:levels',5))*3
   except ValueError:height=15
  buildings.append({'type':'Feature','properties':{'render_height':max(3,min(300,height)),'render_min_height':0},'geometry':mapping(g)})
land=unary_union([g for g in polygonize(unary_union([extent.boundary,*coast])) if g.covers(Point(ox,oy))])
def shift(x,y,z=None):return (x-ox,y-oy)
def round_geometry(g):
 if g['type']=='Polygon':g['coordinates']=[[[round(x,2),round(y,2)] for x,y in ring] for ring in g['coordinates']]
 elif g['type']=='MultiPolygon':g['coordinates']=[[[[round(x,2),round(y,2)] for x,y in ring] for ring in poly] for poly in g['coordinates']]
 return g
for f in buildings:f['geometry']=round_geometry(mapping(set_precision(make_valid(transform(shift,__import__('shapely').geometry.shape(f['geometry']))),.01)))
meta={'snapshot':'2026-11-16','crs':'EPSG:2326','offset':[ox,oy],'extent_wgs84':[114.110,22.265,114.160,22.300],'origin':[114.1347709,22.2855625],'source':'Lands Department 3D Pedestrian Network / OpenStreetMap','scope':'Enabled outdoor non-mechanical links; opening hours and wheelchair barriers not screened.'}
(O/'walking-network.json').write_text(json.dumps({'meta':meta,'nodes':nodes,'edges':edges},separators=(',',':')))
(O/'walking-context.json').write_text(json.dumps({'meta':meta,'land':round_geometry(mapping(transform(shift,land))),'buildings':buildings,'streets':streets},separators=(',',':')))
print(len(nodes),'nodes',len(edges),'edges',len(buildings),'buildings')
print('bytes',[(f.name,f.stat().st_size) for f in O.glob('walking-*.json')])
