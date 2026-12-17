"""Restore the original public product byte-for-byte, without changing its UI or logic."""
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def build():
    manifest=json.loads((ROOT/'product/manifest.json').read_text())
    archive=ROOT/'product/original-static.zip'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=manifest['archive_sha256']:
        raise ValueError('Original product archive has changed')
    target=ROOT/'outputs/product'
    target.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as source:
        for name,digest in manifest['files_sha256'].items():
            if Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError('Unsafe product path')
            payload=source.read('static/'+name)
            if hashlib.sha256(payload).hexdigest()!=digest:raise ValueError('Original product mismatch: '+name)
            destination=target/name;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(payload)
    (ROOT/'outputs/product-provenance.json').write_text(json.dumps({'source_commit':manifest['source_commit'],'entrypoint':'map.html','files_verified':len(manifest['files_sha256']),'application_changes':[],'all_source_files_byte_identical':True},indent=2))
    print(f'Restored {len(manifest["files_sha256"])} unchanged original product files to outputs/product/.')
    return target
if __name__=='__main__':build()
