"""Default reproduction is offline; no credentials or external route calls."""
import argparse,hashlib,json,platform,subprocess,sys,time,zipfile,importlib.metadata,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--skip-buffer-comparison',action='store_true',help='Run A4 charts/route replay without the older A/B/C geometry experiment.')
parser.add_argument('--skip-sampling-check',action='store_true',help='Skip the additional 2.5 m / 1.25 m subdivision diagnostic.')
parser.add_argument('--serve',action='store_true',help='Launch the original product after the checks pass.')
args=parser.parse_args()
node=shutil.which('node')
if not node:raise SystemExit('Node.js 18+ is required for the frozen browser engine. Install Node, reopen the terminal, then run again.')
version=subprocess.check_output([node,'--version'],text=True).strip()
if int(version.lstrip('v').split('.')[0])<18:raise SystemExit('Node.js 18+ is required; found '+version)
output=ROOT/'outputs';output.mkdir(exist_ok=True)
input_hashes=json.loads((ROOT/'data/input-hashes.json').read_text())
for relative,digest in input_hashes.items():
 if hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()!=digest:raise ValueError('Input file changed: '+relative)
manifest=json.loads((ROOT/'data/frozen-manifest.json').read_text())
with zipfile.ZipFile(ROOT/'data/frozen-sources.zip') as archive:
 for name,digest in manifest['sha256'].items():
  if Path(name).name!=name:raise ValueError('Invalid archive member')
  payload=archive.read(name)
  if hashlib.sha256(payload).hexdigest()!=digest:raise ValueError('Frozen input mismatch: '+name)
  destination=ROOT/'data/frozen'/name;destination.parent.mkdir(exist_ok=True);destination.write_bytes(payload)
(ROOT/'data/frozen/manifest.json').write_bytes((ROOT/'data/frozen-manifest.json').read_bytes())
print('Frozen source hashes verified; no network calls.',flush=True)
packages={p:importlib.metadata.version(p) for p in ['geopandas','shapely','networkx','numpy','pyproj','matplotlib']}
import shapely,pyproj
(output/'run-environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'packages':packages,'GEOS':shapely.geos_version_string,'PROJ':pyproj.proj_version_str,'date':time.strftime('%Y-%m-%d'),'network_mode':'offline replay','node':version,'analysis_code_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for folder in ['analysis','web'] for f in (ROOT/folder).glob('*') if f.is_file()}},indent=2))
scripts=['prepare_points.py','a4_sensitivity.py','replay_routes.py']
if not args.skip_buffer_comparison:scripts.append('buffer_methods.py')
scripts+=['export_browser_data.py','build_product.py','replay_prototype.mjs','make_figures.py']
if not args.skip_sampling_check:scripts.append('sampling_check.py')
scripts.append('verify.py')
for script in scripts:
 start=time.time();log=output/(Path(script).stem+'.log')
 with log.open('w') as stream:
  result=subprocess.run([node if script.endswith('.mjs') else sys.executable,str(ROOT/'analysis'/script)],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
 if result.returncode:
  print(log.read_text());raise SystemExit(f'Failed {script}; inspect {log}')
 print(f'PASS {script} ({time.time()-start:.1f}s)',flush=True)
print('Completed. Original product: outputs/product/map.html. Launch with python launch_product.py. Checks: outputs/verification.json.',flush=True)
if args.serve:subprocess.run([sys.executable,str(ROOT/'launch_product.py')],cwd=ROOT,check=True)
