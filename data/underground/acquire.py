"""Cache the official indoor network; no API key or paid map service required."""
import json
import hashlib
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
BASE = 'https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1742809197336_78665/MapServer/0'

def get(params):
    with urllib.request.urlopen(BASE + '/query?' + urllib.parse.urlencode(params), timeout=120) as r:
        data = json.load(r)
    if data.get('error'):
        raise RuntimeError(data['error'])
    return data

if __name__ == '__main__':
    target = ROOT / 'indoor-network.json'
    if not target.exists():
        features = []
        while True:
            data = get(dict(f='json', where='1=1', geometry='114.110,22.265,114.160,22.300',
                geometryType='esriGeometryEnvelope', inSR=4326, outSR=2326,
                spatialRel='esriSpatialRelIntersects', outFields='*', returnZ='true',
                resultOffset=len(features), resultRecordCount=2000, orderByFields='OBJECTID'))
            features.extend(data.get('features', []))
            print(len(features), flush=True)
            if not data.get('exceededTransferLimit'):
                break
            if not data.get('features'):
                raise RuntimeError('Empty intermediate response')
        target.write_text(json.dumps({'features': features}, separators=(',', ':')))
        (ROOT / 'manifest.json').write_text(json.dumps({
            'retrieved_utc': datetime.now(timezone.utc).isoformat(), 'source': BASE,
            'extent_wgs84': [114.110,22.265,114.160,22.300],
            'features': len(features), 'sha256': hashlib.sha256(target.read_bytes()).hexdigest()
        }, indent=2))
    print('Cached source ready:', target)
