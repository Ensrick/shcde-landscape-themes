"""R3: slightly yellower/brighter 3D grass; R2 geometry and density frozen."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r2.py'
code = reference.read_text()
changes = [
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r3', 2),
    ('(48, 82, 17)', '(65, 92, 17)', 1),
    ('(94, 147, 35)', '(123, 161, 36)', 1),
    ('(145, 188, 63)', '(169, 202, 65)', 1),
    ('(182, 206, 98)', '(201, 219, 99)', 1),
    ('MEDITERRANEAN_GRASS_R2_COMPLETE', 'MEDITERRANEAN_GRASS_R3_COMPLETE', 1),
    ('R2_MANIFEST_COMPLETE', 'R3_PARENT_MANIFEST_COMPLETE', 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r3_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r3'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r2'] = 'Grass palette only: warmer yellow-green and slightly brighter; all geometry, scatter, alpha, roughness, normals, soil and lighting unchanged.'
manifest['author_r2_feedback'] = 'That is pretty good; can yellow and brighten the grass a bit?'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R3_MANIFEST_COMPLETE', flush=True)
