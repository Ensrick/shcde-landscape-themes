"""Committed input and saved review consistency; never substitutes for author QA."""
from pathlib import Path
import json, hashlib, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
commit=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(p):return subprocess.check_output(['git','-C',str(ROOT),'show',f'{commit}:{p}'])
def doc(p):return json.loads(blob(p))
base='art/animals/wolf_rest_r13/'
recipes=doc(base+'recipe_receipt.json')
registry=doc('docs/assets/landscape_assets.json')['assets']
assert len(recipes['recipes'])==5
for f in recipes['recipes']:
    data=blob(f['path'])
    assert b'\r\n' not in data and len(data)==f['bytes']
    assert hashlib.sha256(data).hexdigest()==f['sha256']
    assert sum(f in a['files'] for a in registry if a['id'] in recipes['new_registry_ids'])==1
r=doc(base+'review_receipt.json');head=doc(base+'head_audit_r15.json');audit=doc(base+'rest_audit_r14.json')
assert r['status'].startswith('PROPOSED') and not r['installed'] and not r['author_approved']
assert r['scene_sha256']==head['scene_sha256']==audit['scene_sha256']==r['pilot_scene_sha256']==r['private_scene']['sha256']
assert head['pose_samples']==63 and head['original_actions_checked']==171
assert head['max_non_neck_matrix_error']==0
assert max(head['candidate_rest_head_paw_degrees'])<10
assert min(head['baseline_rest_head_paw_degrees'])>40
assert sum(len(a['samples']) for a in audit['actions'])==1595
assert all(a['status']=='PASS_SAMPLED' for a in audit['actions'])
assert any(a['status']=='FAILED' for a in doc(base+'FAILED_R13.json')['actions'])
assert r['rendered_frames']==802 and r['pilot_frames']==60 and len(r['outputs'])==9
print(json.dumps({'commit':commit,'committed_recipes':5,'original_actions_checked':171,
    'body_pose_samples':63,'quarter_frame_samples':1595,'rendered_frames':862,
    'scope':'Saved source consistency; visual/author review pending'},indent=2))
