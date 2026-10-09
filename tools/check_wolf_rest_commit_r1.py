"""Verify committed rest recipes and saved audit identities, not art acceptance."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMMIT = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'


def blob(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{COMMIT}:{path}'])


def doc(path):
    return json.loads(blob(path))


base = 'art/animals/wolf_rest_r9/'
recipes = doc(base + 'recipe_receipt.json')
registry = doc('docs/assets/landscape_assets.json')['assets']
assert len(recipes['recipes']) == 6
for item in recipes['recipes']:
    data = blob(item['path'])
    assert b'\r\n' not in data
    assert len(data) == item['bytes']
    assert hashlib.sha256(data).hexdigest() == item['sha256']
    assert sum(item in a['files'] for a in registry
               if a['id'] in recipes['new_registry_ids']) == 1

receipt = doc(base + 'review_receipt.json')
audit = doc(base + 'rest_audit_r12.json')
failed = doc(base + 'rest_audit_r11_FAILED.json')
assert receipt['status'].startswith('PROPOSED')
assert receipt['author_approved'] is False and receipt['installed'] is False
assert receipt['scene_sha256'] == audit['scene_sha256']
assert receipt['scene_sha256'] == receipt['pilot_scene_sha256']
assert receipt['scene_sha256'] == receipt['private_scene']['sha256']
assert audit['source_scene_sha256'] == receipt['protected_source_sha256']
assert len(audit['preserved_actions']) == receipt['preserved_actions']
assert sum(len(a['samples']) for a in audit['actions']) == 1595
assert all(a['status'] == 'PASS_SAMPLED' for a in audit['actions'])
assert any(a['status'] == 'FAILED' for a in failed['actions'])
assert receipt['rendered_frames'] == 802 and receipt['pilot_frames'] == 60
assert len(receipt['outputs']) == 9
assert receipt['deer_stag_lying_states'] == 'REQUIRED; not implemented'
assert receipt['no_runtime_or_install_changes'] is True
print(json.dumps({'commit': COMMIT, 'committed_recipes': 6,
                  'quarter_frame_samples': 1595, 'rendered_frames': 862,
                  'preserved_actions': len(audit['preserved_actions']),
                  'scope': 'Exact committed input/audit consistency; author review pending'}, indent=2))
