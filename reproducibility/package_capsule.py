"""Package reviewed source files and a generated preview with SHA-256 checksums."""
from pathlib import Path
import argparse,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=ROOT.parent/'output/a4/final/A4_Reproducibility_Capsule_v2.zip')
args=parser.parse_args()
verification=json.loads((ROOT/'outputs/verification.json').read_text())
if verification['status']!='pass':raise SystemExit('Run python run_all.py successfully before packaging.')
files={}
for p in sorted(ROOT.rglob('*')):
    if not p.is_file():continue
    rel=p.relative_to(ROOT)
    if any(part in ['.venv','__pycache__','.ipynb_checkpoints','.git'] for part in rel.parts):continue
    if rel.parts[:2]==('data','frozen') or (rel.parts[0]=='outputs' and str(rel)!='outputs/README.md') or rel.name=='SHA256SUMS.txt':continue
    files[rel.as_posix()]=p.read_bytes()
for name in ['index.html','viewer.css','viewer.js','map-data.js','build.json','vendor/maplibre-gl-5.6.2.js','vendor/maplibre-gl-5.6.2.css']:
    files['preview/'+name]=(ROOT/'outputs/maps'/name).read_bytes()
files['verification/release-results.json']=(ROOT/'outputs/verification.json').read_bytes()
files['SHA256SUMS.txt']=''.join(hashlib.sha256(payload).hexdigest()+'  '+name+'\n' for name,payload in sorted(files.items())).encode()
args.output.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(args.output,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
    for name,payload in sorted(files.items()):
        info=zipfile.ZipInfo('A4_Reproducibility_Capsule/'+name,date_time=(2026,12,17,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,payload)
with zipfile.ZipFile(args.output) as archive:
    assert archive.testzip() is None
print(json.dumps({'zip':str(args.output.resolve()),'files':len(files),'bytes':args.output.stat().st_size,'sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}))
