"""Restore the repository's already-frozen outdoor source without network access."""
from pathlib import Path
import zipfile,hashlib
R=Path(__file__).resolve().parents[2]
F=R/'reproducibility/data/frozen'
def prepare():
    F.mkdir(parents=True,exist_ok=True)
    for name in ['network.json','network-schema.json']:
        p=F/name
        if not p.exists():
            archive=R/'reproducibility/data/frozen-sources.zip'
            with zipfile.ZipFile(archive) as z:p.write_bytes(z.read(name))
    actual=hashlib.sha256((F/'network.json').read_bytes()).hexdigest()
    if actual!='fa1b7a83ce4e6c372cdad657751daf9201d623a5c3a31bc0e401d180b4023867':raise RuntimeError('Outdoor source differs from the frozen snapshot')
if __name__=='__main__':prepare();print('Frozen outdoor source restored and verified.')
