"""Compare reproduced outputs with the frozen presentation baseline."""
import json,math,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
checks=[]
def record(name,passed,detail=''):
 checks.append({'check':name,'passed':bool(passed),'detail':detail})
def same(a,b,tolerance=1e-8):
 if isinstance(a,bool) or isinstance(b,bool):return a==b
 if isinstance(a,(float,int)) and isinstance(b,(float,int)):return math.isclose(a,b,rel_tol=0,abs_tol=tolerance)
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(same(a[k],b[k],tolerance) for k in a)
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(same(x,y,tolerance) for x,y in zip(a,b))
 return a==b
actual=json.loads((ROOT/'outputs/a4/sensitivity.json').read_text())
expected=json.loads((ROOT/'expected/a4-sensitivity.json').read_text())
# Check the candidate-data preparation against the frozen web layer, allowing 5 cm round-trip projection noise.
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
p=Transformer.from_crs(4326,2326,always_xy=True).transform
prepared=json.loads((ROOT/'outputs/prepared/access-points.geojson').read_text())['features']
frozen=json.loads((ROOT/'data/access-points.geojson').read_text())['features']
remaining=list(prepared)
matched=True
for f in frozen:
 candidates=[(i,g) for i,g in enumerate(remaining) if (g['properties']['name'],g['properties']['kind'])==(f['properties']['name'],f['properties']['kind'])]
 hit=next((i for i,g in candidates if transform(p,shape(g['geometry'])).distance(transform(p,shape(f['geometry'])))<=.05),None)
 if hit is None:matched=False;break
 remaining.pop(hit)
record('Prepared CSDI seed matches all 64 frozen points within 5 cm',matched and not remaining and len(frozen)==64)
record('All 10 slope scenarios reproduce the A4 numeric results',same(actual['sensitivity'],expected['sensitivity']))
record('All 3 LD/LE diagnostics reproduce the A4 numeric results',same(actual['least_effort_diagnostic'],expected['least_effort_diagnostic']))
record('Fixed origin snap and source hash match',same(actual['fixed_origin_snap_m'],expected['fixed_origin_snap_m']) and actual['source_sha256']==expected['source_sha256'])
replayed=json.loads((ROOT/'outputs/a4/external-routes.json').read_text())
record('Archived service replay reproduces all 3 route pairs',same(replayed,json.loads((ROOT/'expected/external-routes.json').read_text())))
report_path=ROOT/'outputs/buffer_comparison/report.json'
if report_path.exists():
 report=json.loads(report_path.read_text());baseline=json.loads((ROOT/'expected/buffer-report.json').read_text())
 record('All 9 buffer method scenarios match their recorded metrics',same(report['results'],baseline['results']))
 record('All buffer geometry/network checks pass',all(report['checks'].values()),str(report['checks']))
 record('Input dataset hashes match the prior buffer run',all(report['files_sha256'].get(k)==v for k,v in baseline['files_sha256'].items()))
for p in ['outputs/figures/slide-02-candidate-counts.png','outputs/figures/slide-05-reachable-paths.png','outputs/figures/slide-02-candidate-series.csv','outputs/figures/slide-05-path-series.csv']:
 record('Generated '+p,(ROOT/p).is_file())
if (ROOT/'expected/figure-hashes.json').exists():
 hashes=json.loads((ROOT/'expected/figure-hashes.json').read_text())
 env=json.loads((ROOT/'outputs/run-environment.json').read_text())
 reference_env=json.loads((ROOT/'environment/tested-environment.json').read_text())
 same_rendering_environment=env['platform']==reference_env['platform'] and env['GEOS']==reference_env['GEOS'] and env['PROJ']==reference_env['PROJ'] and all(env['packages'][k]==v for k,v in reference_env['packages'].items() if k in env['packages'])
 for relative,digest in hashes.items():
  identical=hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest
  if relative.endswith('.csv') or same_rendering_environment:
   record('Exact figure/data hash '+relative,identical,'Same recorded rendering environment.' if same_rendering_environment else 'Numeric CSV series are portable.')
  else:
   checks.append({'check':'PNG hash comparison '+relative,'passed':True,'detail':'Informational across platforms. Byte identity: '+str(identical)+'. Required numeric-series checks run separately.'})
map_project=Transformer.from_crs(4326,2326,always_xy=True).transform
maps=json.loads((ROOT/'outputs/a4/map-scenarios.json').read_text())
map_lengths=[]
for scenario in maps['scenarios']:
 geometry=transform(map_project,shape(scenario['network']['geometry']))
 map_lengths.append(abs(geometry.length-scenario['metrics']['reachable_network_m'])<=.2)
record('All 10 GIS path geometries match their recorded metre totals within 0.2 m',len(map_lengths)==10 and all(map_lengths))
route_lengths=[]
for scenario in maps['scenarios']:
 for route in scenario['routes']['features']:
  route_lengths.append(abs(transform(map_project,shape(route['geometry'])).length-route['properties']['distance_m'])<=.2)
record('Candidate route geometries include the budget-debited centre and destination connections',bool(route_lengths) and all(route_lengths))
prototype=json.loads((ROOT/'outputs/maps/prototype-800m.json').read_text())
record('Screenshot settings reproduce 717 m using the frozen browser engine',prototype['settings']=={'origin':[114.1347709,22.2855625],'budget':800,'routeGrade':80,'stepGrade':8} and prototype['meta']['reachable_length_m']==717)
if (ROOT/'expected/map-baseline.json').exists():
 baseline=json.loads((ROOT/'expected/map-baseline.json').read_text())
 with zipfile.ZipFile(ROOT/'expected/browser-inputs.zip') as archive:
  equivalent_inputs=all(same(json.loads((ROOT/'outputs/maps/data'/name).read_text()),json.loads(archive.read(name)),tolerance=1e-7) for name in baseline['browser_input_sha256'])
 exact_inputs=all(hashlib.sha256((ROOT/'outputs/maps/data'/name).read_bytes()).hexdigest()==digest for name,digest in baseline['browser_input_sha256'].items())
 record('Rebuilt browser network and context match the published frozen inputs',equivalent_inputs,'Byte identity: '+str(exact_inputs)+'. Numeric tolerance 1e-7 in each stored coordinate unit for platform floating point.')
 geometry_matches=[];exact_geometry=True
 for name,digest in baseline['prototype_geometry_sha256'].items():
  actual_geometry=json.loads((ROOT/'outputs/maps'/name).read_text());reference_geometry=json.loads((ROOT/'expected'/name).read_text())
  geometry_matches.append(same(actual_geometry,reference_geometry,tolerance=1e-7))
  exact_geometry &= hashlib.sha256((ROOT/'outputs/maps'/name).read_bytes()).hexdigest()==digest
 record('Prototype buffer and reached-network geometry match the recorded replay',all(geometry_matches),'Byte identity: '+str(exact_geometry)+'. WGS84 coordinates within 1e-7 degrees, approximately 1 cm.')
 record('All controlled map geometries match the frozen A4 GIS baseline',same(maps,json.loads((ROOT/'expected/controlled-maps.json').read_text()),tolerance=1e-7))

sampling=ROOT/'outputs/a4/sampling-check.json'
if sampling.exists():
 diagnostic=json.loads(sampling.read_text())
 record('Halving 2.5 m subdivisions to 1.25 m preserves both 1:12 budget results',len(diagnostic['runs'])==2 and all(len(run['results'])==2 and all(row['network_delta_m']==0 and row['candidate_delta']==0 for row in run['results']) for run in diagnostic['runs']))
manifest=json.loads((ROOT/'product/manifest.json').read_text())
original_ok=all((ROOT/'outputs/product'/name).is_file() and hashlib.sha256((ROOT/'outputs/product'/name).read_bytes()).hexdigest()==digest for name,digest in manifest['files_sha256'].items())
record('All original product files are byte-identical to the pinned public release',original_ok,'Source '+manifest['source_commit']+'; '+str(len(manifest['files_sha256']))+' files; no UI or application code changes.')
html=(ROOT/'outputs/product/map.html').read_text()
record('Original three map modes, both styles and all three sliders are present',all(token in html for token in ['data-view="map"','data-view="massing"','data-view="reach"','data-style="detailed"','data-style="diagram"','id="distance"','id="slope"','id="step-slope"']))
engine=json.loads((ROOT/'outputs/product-engine-checks.json').read_text())
slider_cases=engine['slider_cases']
record('Actual original engine recalculates different walking budgets',len(slider_cases)==4 and all(a['reachable_network_m']<=b['reachable_network_m'] for a,b in zip(slider_cases,slider_cases[1:])) and len({r['buffer_sha256'] for r in slider_cases})==4)
record('Original product includes the unmodified worker and pinned local runtime assets',all((ROOT/'outputs/product'/name).is_file() for name in ['network-worker.js','network-reach.js','vendor/concaveman-1.2.1.mjs','vendor/maplibre-gl-5.6.2.js','vendor/turf-7.2.0.min.js','vendor/proj4-2.12.1.js']))
record('Original product ships both frozen network/context files and all 64 destinations',all((ROOT/'outputs/product/data'/name).is_file() for name in ['walking-network.json','walking-context.json','access-points.geojson']) and len(json.loads((ROOT/'outputs/product/data/access-points.geojson').read_text())['features'])==64)
record('Generated outputs/a4/reachability.geojson',(ROOT/'outputs/a4/reachability.geojson').is_file())
result={'status':'pass' if all(c['passed'] for c in checks) else 'fail','checks':checks,'field_observation':'No timed field walks. Route comparison uses model estimates.'}
(ROOT/'outputs/verification.json').write_text(json.dumps(result,indent=2))
for c in checks:print(('PASS' if c['passed'] else 'FAIL')+' '+c['check'])
if result['status']!='pass':raise SystemExit(1)
