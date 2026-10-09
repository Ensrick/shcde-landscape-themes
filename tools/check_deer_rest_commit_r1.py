"""Check committed recipe bytes against actual saved review/native evidence."""
from pathlib import Path
import json,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
commit=sys.argv[1]
def blob(path):return subprocess.check_output(['git','-C',str(ROOT),'show',commit+':'+path])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads(blob('art/animals/deer_rest_r1/REVIEW_RECEIPT.json'))
registry=json.loads(blob('docs/assets/landscape_assets.json'))
registered={f['path']:f['sha256'] for a in registry['assets'] for f in a['files']}
for p,h in d['input_sha256'].items():
 assert sha(ROOT/p)==h,(p,'Working source changed')
 assert registered[p]==h,(p,'Registration mismatch')
 if p.startswith('tools/'):assert hashlib.sha256(blob(p)).hexdigest()==h,(p,'Committed recipe differs')
for a in d['animals']:
 for key in ['source','scene','audit','render_manifest','pilot_manifest']:
  assert sha(ROOT/a[key]['path'])==a[key]['sha256'],(a['animal'],key)
 audit=json.loads((ROOT/a['audit']['path']).read_text(encoding='utf-8'))
 assert audit['status'].startswith('PASS') and audit['scene_sha256']==a['scene']['sha256']
 assert audit['original_actions_checked']==(55 if a['animal']=='deer' else 57)
 assert sum(len(c['samples']) for c in audit['actions'])==1203
 assert max(audit['joins_max_vertex_error_m'].values())<.003
 m=json.loads((ROOT/a['render_manifest']['path']).read_text(encoding='utf-8'))
 assert len(m['frames'])==606 and m['scene_sha256']==a['scene']['sha256']
 hashes=[(r['image'],sha(ROOT/r['image'])) for r in m['frames']]
 assert hashlib.sha256(json.dumps(hashes,separators=(',',':')).encode()).hexdigest()==a['png_bank_sha256']
 pilot=json.loads((ROOT/a['pilot_manifest']['path']).read_text(encoding='utf-8'))
 assert len(pilot['frames'])==60 and pilot['scene_sha256']==a['scene']['sha256']
 for f in a['downloads']:
  assert sha(Path.home()/f['path'])==f['sha256'],f['path']
assert d['status'].startswith('PROPOSED') and not d['installed']
print('DEER_REST_COMMIT_PASS',commit,'2 native scenes;112 protected actions;2406 saved samples;1212 full+120 pilot frames; review/backup hashes verified')
