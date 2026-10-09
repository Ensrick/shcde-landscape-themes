"""Exact committed recipe/audit identity check; visual acceptance stays pending."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];commit=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def blob(p):return subprocess.check_output(['git','-C',str(ROOT),'show',f'{commit}:{p}'])
def doc(p):return json.loads(blob(p))
base='art/animals/wolf_rest_r16/'
recipes=doc(base+'recipe_receipt.json');registry=doc('docs/assets/landscape_assets.json')['assets']
assert len(recipes['recipes'])==4
for f in recipes['recipes']:
    b=blob(f['path']);assert b'\r\n' not in b
    assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
    assert sum(f in a['files'] for a in registry if a['id'] in recipes['new_registry_ids'])==1
r=doc(base+'review_receipt.json');a=doc(base+'neck_audit_r16.json');g=doc(base+'rest_audit_r16.json')
assert r['status'].startswith('PROPOSED') and not r['installed'] and not r['author_approved']
assert r['scene_sha256']==a['scene_sha256']==g['scene_sha256']==r['pilot_scene_sha256']==r['private_scene']['sha256']
assert a['original_actions_checked']==174 and a['pose_samples']==63 and a['max_non_neck_matrix_error']==0
assert max(a['candidate_rest_head_paw_degrees'])<10
for b,n in zip(a['baseline_rest_neck'],a['candidate_rest_neck']):
    assert n['neck_vertices']>50 and n['head_z']-b['head_z']>.03
    assert n['neck_skin_p10_z']-b['neck_skin_p10_z']>.01
    assert min(n['neck_inclination_degrees'].values())>70
assert sum(len(x['samples']) for x in g['actions'])==1595
assert all(x['status']=='PASS_SAMPLED' for x in g['actions'])
assert r['rendered_frames']==802 and r['pilot_frames']==60 and len(r['outputs'])==10
print(json.dumps({'commit':commit,'committed_recipes':4,'original_actions_checked':174,
 'body_pose_samples':63,'quarter_frame_samples':1595,'review_frames':862,
 'scope':'Actual committed byte/measurement identity; visual and author review pending'},indent=2))
