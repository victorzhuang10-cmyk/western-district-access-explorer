"""Build a portable, tile-free 2D/3D GIS viewer from this run's exported geometry."""
import hashlib,json,shutil
from pathlib import Path
from pyproj import Transformer
from shapely.geometry import shape,mapping,LineString
from shapely.ops import transform
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/maps'
read=lambda p:json.loads((ROOT/p).read_text())
data=read('outputs/a4/map-scenarios.json')
prototype=read('outputs/maps/prototype-800m.json')
context=read('outputs/maps/data/walking-context.json')
unproject=Transformer.from_crs(2326,4326,always_xy=True).transform
ox,oy=context['meta']['offset']
def world(x,y,z=None):return unproject(x+ox,y+oy)
buildings={'type':'FeatureCollection','features':prototype['buildings']}
streets={'type':'FeatureCollection','features':[{'type':'Feature','properties':{},'geometry':mapping(transform(world,LineString(line)))} for line in context['streets'] if len(line)>1]}
land={'type':'Feature','properties':{},'geometry':mapping(transform(world,shape(context['land'])))}
routes={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'name':p['name'],'distance_m':p['distance_m']},'geometry':{'type':'LineString','coordinates':p['path']}} for p in prototype['places'] if p['route_exists']]}
metrics={'budget_m':800,'local_cap_deg':8,'overall_cap_deg':80,'reachable_network_m':prototype['meta']['reachable_length_m'],'candidate_count':len(routes['features']),'candidates':[{'name':p['name'],'distance_m':round(p['distance_m'],1)} for p in prototype['places'] if p['route_exists']]}
data['scenarios'].insert(0,{'id':'prototype-800-80-8','metrics':metrics,'network':prototype['network'],'routes':routes,'buffer':prototype['feature'],'kind':'prototype'})
data.update({'buildings':buildings,'streets':streets,'land':land,'all_points':read('data/access-points.geojson'),'source_snapshot':'2026-11-16','build_id':hashlib.sha256((ROOT/'outputs/a4/reachability.geojson').read_bytes()+(ROOT/'outputs/maps/prototype-buffer.geojson').read_bytes()).hexdigest()[:16]})
# JavaScript assignment allows offline file:// opening without fetch/CORS.
(OUT/'map-data.js').write_text('window.A4_MAP_DATA='+json.dumps(data,separators=(',',':'),allow_nan=False)+';\n')
for name in ['index.html','viewer.js','viewer.css']:
    shutil.copy2(ROOT/'web'/name,OUT/name)
(OUT/'vendor').mkdir(exist_ok=True)
for name in ['maplibre-gl-5.6.2.js','maplibre-gl-5.6.2.css']:
    shutil.copy2(ROOT/'web/vendor'/name,OUT/'vendor'/name)
(OUT/'build.json').write_text(json.dumps({'build_id':data['build_id'],'source_sha256':read('outputs/a4/sensitivity.json')['source_sha256'],'prototype_settings':prototype['settings'],'scenarios':[{'id':s['id'],'metrics':s['metrics']} for s in data['scenarios']],'map_data_sha256':hashlib.sha256((OUT/'map-data.js').read_bytes()).hexdigest()},indent=2))
print('Built outputs/maps/index.html: 10 controlled scenarios + exact frozen browser replay; no remote tiles, fonts or APIs.')
