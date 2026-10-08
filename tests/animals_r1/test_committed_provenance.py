"""Verify actual Git blob bytes, not just dirty-tree art recipes (L-28 regression)."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
ref=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(path):
    return subprocess.check_output(['git','-C',str(ROOT),'show',f'{ref}:{path}'])
registry=json.loads(blob('docs/assets/landscape_assets.json'))
checked=[]
for asset in registry['assets']:
    if not asset['id'].startswith(('animals_','quaternius_animals')):continue
    assert asset['status']=='VERIFIED'
    for record in asset['files']:
        path=record['path']
        if path.startswith('assets_src/'):
            # Source models intentionally stay outside Git; locally check the registered originals.
            actual=(ROOT/path).read_bytes()
        else:
            actual=blob(path)
            assert b'\r\n' not in actual, f'Unexpected CRLF recipe: {path}'
        assert len(actual)==record['bytes'],f'Registered byte count changed: {path}'
        assert hashlib.sha256(actual).hexdigest()==record['sha256'],f'Committed provenance mismatch: {path}'
        checked.append(path)
assert len(checked)==9, 'Expected three original models and six recipes'
print('ANIMAL_COMMITTED_PROVENANCE_OK',ref,len(checked))
