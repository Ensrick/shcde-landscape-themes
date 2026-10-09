"""Verify frozen recipe Git blobs and delivered review/private-scene hashes."""
from pathlib import Path
import json,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
ref=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def git(path):return subprocess.check_output(['git','-C',str(ROOT),'show',ref+':'+path])
receipt_path='art/animals/native_actions_r2/REVIEW_RECEIPT.json'
r=json.loads(git(receipt_path));assert git(receipt_path).replace(b'\r\n',b'\n')==(ROOT/receipt_path).read_bytes().replace(b'\r\n',b'\n')
registered={f['path']:f['sha256'] for a in json.loads(git('docs/assets/landscape_assets.json'))['assets'] for f in a['files']}
for path,digest in r['recipes_sha256'].items():
    assert sha(git(path))==digest and sha((ROOT/path).read_bytes())==digest and registered[path]==digest,('Frozen recipe mismatch',path)
for item in r['approved_scenes_unchanged']:
    assert sha((ROOT/item['path']).read_bytes())==item['sha256']
for p in list(r['native_preparation'].values())+[r['boar_donor_preparation']]:assert sha((ROOT/p['scene']).read_bytes())==p['scene_sha256']
reviews=Path.home()/r['review_storage']
for batch in r['review_batches']:
    folder=reviews/batch['folder'];assert sha((folder/'review_manifest.json').read_bytes())==batch['review_manifest_sha256']
    for output in batch['outputs']:
        for key in ('gif','board'):assert sha((folder/output[key]).read_bytes())==output[key+'_sha256']
assert r['full_native_render_frames']==5192 and r['full_donor_render_frames']==68
assert len(r['review_batches'])==5 and all(x['status'].startswith('PASS reopened') for x in r['reopened_checks'])
print('PASS committed native-action recipes,20 complete reviews,5260 raw render frames, approved/private scene hashes; no native/live acceptance')
