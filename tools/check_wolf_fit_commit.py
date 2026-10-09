"""Check actual committed recipe blobs against provenance, independent of checkout."""
from pathlib import Path
import json,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
commit=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(path):
    return subprocess.check_output(['git','-C',str(ROOT),'show',f'{commit}:{path}'])
registry=json.loads(blob('docs/assets/landscape_assets.json'))
entry=next(a for a in registry['assets'] if a['id']=='wolf_demo_fit_r1_recipes')
assert len(entry['files'])==10,'Unexpected recipe set; inspect intentionally before extending'
checked=[]
for f in entry['files']:
    data=blob(f['path']);assert b'\r\n' not in data,f['path']
    assert hashlib.sha256(data).hexdigest()==f['sha256'],f['path']
    assert len(data)==f['bytes'],f['path'];checked.append(f['path'])
source=next(a for a in registry['assets'] if a['id']=='wolf_demo_wildmesh_r1')
receipt=json.loads(blob('art/animals/wolf_demo_fit_r1/source_receipt.json'))
assert source['license']==receipt['license']=='CC-BY-NC-4.0'
assert receipt['source_uid']=='8840b859a566485c874a27b1731e1db8'
assert source['files']==receipt['files'] and len(source['files'])==2
assert 'WildMesh 3D' in blob('CREDITS.md').decode()
audit=json.loads(blob('art/animals/wolf_demo_fit_r1/audit_r4.json'))
ground=json.loads(blob('art/animals/wolf_demo_fit_r1/retarget_r4.json'))
preview=json.loads(blob('art/animals/wolf_demo_fit_r1/preview.json'))
assert audit['scene_sha256']==ground['scene_sha256']==preview['scene_sha256']
assert len(audit['samples'])==1262 and len(ground['actions'])==12
assert preview['review_frames']==606
print(json.dumps({'commit':commit,'checked_committed_recipes':checked,'source_licence_identity':True,
 'reopened_samples':len(audit['samples']),'review_frames':preview['review_frames'],
 'note':'Input/receipt consistency only, not visual or in-game approval.'},indent=2))
