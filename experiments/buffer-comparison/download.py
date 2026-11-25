"""Restore frozen inputs first; download only when neither cache nor archive exists."""
import hashlib
import json
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'source'
ROOT.mkdir(parents=True, exist_ok=True)
NAMES = ('network.json', 'network-schema.json', 'osm.json')
archive = ROOT / 'snapshots.zip'
if archive.exists():
    with zipfile.ZipFile(archive) as bundle:
        for name in NAMES:
            if not (ROOT / name).exists():
                (ROOT / name).write_bytes(bundle.read(name))


def get(url, params=None):
    if params:
        url += '?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=120) as response:
        return json.load(response)


base = 'https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1637222018065_52265/MapServer/0'
if not (ROOT / 'network.json').exists():
    features, offset = [], 0
    while True:
        data = get(base + '/query', dict(f='json', where='1=1', geometry='114.110,22.265,114.160,22.300',
                   geometryType='esriGeometryEnvelope', inSR=4326, outSR=2326,
                   spatialRel='esriSpatialRelIntersects', outFields='*', returnZ='true',
                   resultOffset=offset, resultRecordCount=3000, orderByFields='OBJECTID'))
        if 'error' in data or not data.get('features'):
            raise RuntimeError('Network download failed or returned an empty page: ' + str(data.get('error')))
        features.extend(data['features'])
        if not data.get('exceededTransferLimit'):
            break
        offset += len(data['features'])
    (ROOT / 'network.json').write_text(json.dumps({'features': features}))
if not (ROOT / 'network-schema.json').exists():
    (ROOT / 'network-schema.json').write_text(json.dumps(get(base, {'f': 'json'})))
if not (ROOT / 'osm.json').exists():
    query = '[out:json][timeout:100];(way[building](22.270,114.115,22.300,114.155);way[highway](22.270,114.115,22.300,114.155);way[natural=coastline](22.255,114.100,22.310,114.170););out geom;'
    for host in ['https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter']:
        try:
            (ROOT / 'osm.json').write_text(json.dumps(get(host, {'data': query})))
            break
        except Exception as error:
            print(error)
    else:
        raise RuntimeError('OSM sources unavailable')
manifest_path = ROOT / 'manifest.json'
if manifest_path.exists():
    manifest = json.loads(manifest_path.read_text())
    for name, digest in manifest['sha256'].items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != digest:
            raise RuntimeError(f'{name} differs from the frozen experiment. Restore snapshots.zip before comparing recorded results.')
print('Source inputs ready; snapshot hashes verified.' if manifest_path.exists() else 'Source inputs ready; no frozen manifest available.')
