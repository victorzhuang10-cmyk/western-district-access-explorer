"""Run the complete workflow while Python/Node outbound connections fail."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
guard=ROOT/'verification/network_guard'
log=ROOT/'outputs/network-attempts.log'
log.parent.mkdir(exist_ok=True)
if log.exists():log.unlink()
env=dict(os.environ)
env['PYTHONPATH']=str(guard)+os.pathsep+env.get('PYTHONPATH','')
env['NODE_OPTIONS']=(env.get('NODE_OPTIONS','')+' --require '+json.dumps(str(guard/'node-guard.cjs'))).strip()
env['A4_NETWORK_LOG']=str(log)
subprocess.run([sys.executable,str(ROOT/'run_all.py')],cwd=ROOT,env=env,check=True)
if log.exists() and log.read_text():raise SystemExit(log.read_text())
print('PASS: regenerated all outputs with outbound Python/Node connections blocked; no attempts recorded.')
