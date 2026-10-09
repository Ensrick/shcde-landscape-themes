"""Verify committed death-review recipes against actual private evidence bytes."""
from pathlib import Path
import sys,json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ref=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(path):return subprocess.check_output(['git','-C',str(ROOT),'show',f'{ref}:{path}'])
registry=json.loads(blob('docs/assets/landscape_assets.json'))
receipt=json.loads(blob('art/animals/death_effects_r1/REVIEW_RECEIPT.json'))
for path,h in receipt['recipes_sha256'].items():
 assert hashlib.sha256(blob(path)).hexdigest()==h and sha(ROOT/path)==h,path
 entry=next(f for a in registry['assets'] for f in a['files'] if f['path']==path);assert entry['sha256']==h
for rec in receipt['preparation']['animals']:
 assert sha(ROOT/rec['scene'])==rec['scene_sha256'];assert sha(ROOT/rec['source_scene'])==rec['source_sha256']
for path,h in receipt['evidence_sha256'].items():assert sha(ROOT/path)==h,path
destination=Path.home()/'Downloads/Byzantine Animal Deaths R1'
for o in receipt['package']['outputs']:
 for key,hkey in [('gif','gif_sha256'),('board','board_sha256'),('comparison','sha256')]:
  if key in o:assert sha(destination/o[key])==o[hkey],o[key]
for path,h in receipt['package']['inputs_sha256'].items():assert sha(ROOT/path)==h,path
assert sha(destination/'index.html')==receipt['package']['review_page_sha256']
print('PASS committed recipe registry, five source/candidate scenes, raw render evidence and all review outputs; author/native/live acceptance remains pending')
