"""Check exact committed recipe bytes and local review receipts, not release approval."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rev=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(path):
 return subprocess.check_output(['git','-C',str(ROOT),'show',rev+':'+path])
registry=json.loads(blob('docs/assets/landscape_assets.json'))
checked=[]
for a in registry['assets']:
 if not (a['id'].startswith('bear_boar_') or a['id']=='check_bear_boar_commit_r1'):continue
 for f in a['files']:
  assert hashlib.sha256(blob(f['path'])).hexdigest()==f['sha256'],f['path']
  assert sha(ROOT/f['path'])==f['sha256'],f['path']
  checked.append(f['path'])
receipt=json.loads(blob('art/animals/bear_boar_r1/REVIEW_RECEIPT.json'))
for a in receipt['preparation']['animals']:
 assert sha(ROOT/a['source'])==a['source_sha256']
 assert sha(ROOT/a['scene'])==a['scene_sha256']
for a in receipt['review']['animals']:
 assert sha(Path(a['private_backup']))==a['native_scene_sha256']
 for f in a['files']:assert sha(Path(f['path']))==f['sha256'],f['path']
 for f in a['input_frames']:assert sha(ROOT/f['path'])==f['sha256'],f['path']
for a in registry['assets']:
 if a['id'] in ('boar_personal_review_r1','bear_wildmesh_r1'):
  for f in a['files']:assert sha(ROOT/f['path'])==f['sha256'],f['path']
intake=json.loads(blob('art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json'))
assert intake['release_block']
print(json.dumps({'local_review_integrity':'PASS','commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse',rev]).decode().strip(),'checked_recipes':checked,'animation_author_approval':'PENDING','boar_public_release':'BLOCKED','installation':'NONE'},indent=2))
