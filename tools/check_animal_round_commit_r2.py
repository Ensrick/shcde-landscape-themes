"""Check committed R2 recipes/receipts, without treating them as art approval."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMMIT = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'


def blob(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{COMMIT}:{path}'])


def document(path):
    return json.loads(blob(path))


receipt = document('art/animals/review_r2/review_receipt.json')
registry = {a['id']: a for a in document('docs/assets/landscape_assets.json')['assets']}
assert receipt['status'].startswith('PROPOSED')
assert receipt['no_runtime_or_install_changes'] is True
assert len(receipt['recipe_files']) == 15
checked = []
for f in receipt['recipe_files']:
    data = blob(f['path'])
    assert b'\r\n' not in data, f['path']
    assert len(data) == f['bytes'], f['path']
    assert hashlib.sha256(data).hexdigest() == f['sha256'], f['path']
    entries = [a for k, a in registry.items() if k in receipt['new_registry_ids']
               and f in a['files']]
    assert len(entries) == 1, f['path']
    checked.append(f['path'])

sources = document(receipt['source_receipt'])['assets']
for source in sources:
    if source['status'] == 'VERIFIED':
        entry = registry[source['id']]
        # Intake retains archive-member paths; registry stores deployed input identity.
        # Verify the entire ordered identity set without dropping path/hash/byte checks.
        fields = ('path', 'sha256', 'bytes')
        assert [{k: f[k] for k in fields} for f in source['files']] == entry['files']
        assert all(f['archive_member'] and
                   Path(f['archive_member']).name == Path(f['path']).name
                   for f in source['files'])
        assert source['license'] == entry['license']
assert registry['deer_demo_wildmesh_r1']['license'] == 'CC-BY-NC-4.0'
assert registry['bear_wildmesh_r1']['license'] == 'CC-BY-4.0'

sample_total = render_total = 0
for animal in receipt['animals']:
    audit = document(animal['audit'])
    assert animal['installed'] is False and animal['author_approved'] is False
    assert audit['scene_sha256'] == animal['scene_sha256']
    assert len(audit['actions']) == len(animal['clips'])
    samples = sum(len(a['samples']) for a in audit['actions'])
    assert samples == animal['half_frame_samples']
    assert all(a['floor_status'] == 'PASS_SAMPLED' and a['scale_status'] == 'PASS'
               for a in audit['actions'])
    assert audit['source_preservation']['native_actions']
    assert len(animal['outputs']) == 2 * len(animal['clips'])
    assert all(c['min_visible_z_at_render_scale'] >= -0.00401
               for c in animal['clips'])
    assert sum(c['rendered_frames'] for c in animal['clips']) == animal['rendered_frames']
    sample_total += samples
    render_total += animal['rendered_frames']
assert sample_total == 4175 and render_total == 4200
assert any(p['sha256'] == '830348bbfa980b7fb0d287cc7ce5a444ff519d5c697c390db54439ecdf9ed7a5'
           for p in receipt['private_scenes'])
print(json.dumps({'commit': COMMIT, 'committed_recipes': len(checked),
                  'half_frame_samples': sample_total, 'rendered_frames': render_total,
                  'scope': 'Exact input/receipt consistency; not animation or in-game acceptance'}, indent=2))
