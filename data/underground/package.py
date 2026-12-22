"""Package the current original viewer and its actual analysis, with frozen inputs."""
from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path(__file__).resolve().parents[2]
study=R/'static/route-study'
for source,name in [(R/'reproducibility/AI_PROMPT_LOG.md','AI_PROMPT_LOG.md'),*[(R/'data/underground'/n,n) for n in ['design-brief.md','technical-checks.md','parameters.json','reflection-note.md']]]:
    (study/name).write_bytes(source.read_bytes())
files={}
def add(path,arc=None):
    path=Path(path);files[arc or path.relative_to(R).as_posix()]=path.read_bytes()
for name in ['map.html','index.html','app.js','styles.css','network-reach.js','network-worker.js']:
    add(R/'static'/name)
for folder in ['static/vendor','static/data','data/underground']:
    for p in (R/folder).rglob('*'):
        if p.is_file() and p.suffix not in ['.pdf','.png'] and '__pycache__' not in p.parts:add(p)
for p in (R/'static/route-study').iterdir():
    if p.is_file() and p.suffix!='.zip':add(p)
for name in ['network.json','network-schema.json']:
    add(R/'reproducibility/data/frozen'/name)
add(R/'reproducibility/AI_PROMPT_LOG.md')
for p in (R/'output/a4/underground-rerun').iterdir():
    if p.is_file() and p.name!='delivery.json' and p.suffix in ['.json','.geojson','.log']:add(p)
files['README.md']=('''# Reproduce the current original Western District GIS

Start here, from this extracted folder:

    python3 launch_product.py

This runs the same original map.html with its 2D, 3D City and 3D Reach controls. Python's standard library is sufficient to open the product. External basemap / detailed tiles require internet; the frozen route network, context buildings and study figures are bundled.

To repeat the actual promenade computations, install Node.js 22+ and run:

    node data/underground/test_engine.mjs
    node data/underground/rerun.mjs
    node data/underground/facility_sensitivity.mjs
    node data/underground/product_context.mjs
    node data/underground/technical_checks.mjs

Run from the extracted folder. No API key or paid data is required. Read data/underground/README.md for definitions, source dates, field limitations and optional Python source rebuild instructions. The snapshot is frozen; do not delete the cached inputs when reproducing it.

The current documented result is 596.0269 m / 9.9338 minutes at a 12° local cap and 30° net cap, with first budget tick 600 m. That is an exploratory model result, not an accessibility certificate.

The physical-product user profile, qualitative author observations and proposed design questions are in data/underground/design-brief.md. AI assistance and computational checks are disclosed in reproducibility/AI_PROMPT_LOG.md. No participant walking times or physical product tests are recorded. The optional product-context script independently routes the outward and return trips; its slower-pace examples are hypothetical and exclude pauses.

The completed crit-sheet audit is in data/underground/technical-checks.md and its exact parameter dictionary in parameters.json. The optional Python technical_figures.py reconstructs the archived rounded Whitty diagnostic and overlays all six saved provider responses in data/underground/external. It uses the pinned GIS environment and makes no route-service requests. The strict zero is sensitive to a coherent height change of only 4.9 mm on a fixed path. This is a sensitivity witness, not measured accuracy or probability. A duplicate origin-edge branch counting issue is repaired; the selected 596 m route is unchanged.

The author's one-page Reflection Note is included as static/route-study/Reflection_Note.pdf, with editable text in data/underground/reflection-note.md. It connects site knowledge with the author's exploration of upcycled cushions and mattresses and states the remaining access and product-testing limits.
''').encode()
files['launch_product.py']=b'''from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import functools, webbrowser, json, hashlib, sys
ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'manifest.json').read_text())
for name,digest in manifest['sha256'].items():
    if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise SystemExit('File changed: '+name)
print('Frozen application and inputs verified.')
if '--check' in sys.argv:raise SystemExit(0)
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/'static'))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
url='http://127.0.0.1:'+str(server.server_port)+'/map.html?budget=600&local=12&overall=30&stairs=exclude'
print('Original GIS: '+url,flush=True)
webbrowser.open(url)
try:server.serve_forever()
except KeyboardInterrupt:server.server_close()
'''
manifest={'product':'Original Western District GIS with unpaid underground extension','source_dates':{'outdoor':'2026-11-16','indoor':json.loads((R/'data/underground/manifest.json').read_text())['retrieved_utc']},'sha256':{name:hashlib.sha256(b).hexdigest() for name,b in files.items()}}
files['manifest.json']=json.dumps(manifest,indent=2).encode()
out=R/'static/route-study/reproduce.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,b in sorted(files.items()):z.writestr('Western_District_GIS/'+name,b)
shutil.copyfile(out,R/'static/A4_Reproducibility_Capsule.zip')
print(json.dumps({'archive':str(out),'files':len(files),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
