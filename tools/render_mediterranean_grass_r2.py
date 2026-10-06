"""R2: corrected coverage, larger/brighter existing grass and almost-bare Earth.

Checked edits to frozen R1; all R1 evidence and approved soil remain intact.
"""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r1.py'
code = reference.read_text()
changes = [
    ("'work/mediterranean_grass_r1'", "'work/mediterranean_grass_r2'", 2),
    ('(34, 57, 12)', '(48, 82, 17)', 1),
    ('(68, 108, 24)', '(94, 147, 35)', 1),
    ('(110, 151, 43)', '(145, 188, 63)', 1),
    ('(156, 178, 72)', '(182, 206, 98)', 1),
    ('period, cell = 16., .5', 'period, cell = 16., .125', 1),
    ('range(-2, 3)', 'range(-3, 4)', 2),
    ('% 32', '% 128', 2),
    ('range(12 * 256)', 'range(65 * 256)', 1),
    ('scale = min(2.40, height / native_h) * rng.uniform(.97, 1.03)',
     'scale = 1.30 * min(2.40, height / native_h) * rng.uniform(.97, 1.03)', 1),
    ("families = [('scrub', 'Sparse', 3), ('thick_scrub', 'Medium', 6), ('oasis', 'Thick', 12)]",
     "families = [('earth', 'Almost bare', .15), ('scrub', 'Thin', 7), ('thick_scrub', 'Medium', 24), ('oasis', 'Thick', 65)]", 1),
    ('obj.hide_render = i >= count * 256',
     "obj.hide_render = (i >= int(count * 256)) or (key == 'earth' and i % 4 != 1)", 1),
    ("'field_root_count': count * 256", "'field_root_count': int(count * 256)", 1),
    ('MEDITERRANEAN_GRASS_R1_COMPLETE', 'MEDITERRANEAN_GRASS_R2_COMPLETE', 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r2_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r2'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r1'] = {
    'soil': 'identical approved R5', 'grass_uniform_scale_multiplier': 1.30,
    'colour': 'brighter shared green palette on copied 3D shaders',
    'coverage_targets': {'earth': 'almost none', 'scrub': [.30, .40],
                         'thick_scrub': [.70, .80], 'oasis': [.95, 1.]},
}
manifest['grass_size_baseline'] = 'R1 existing Medium01/02 grass, uniformly enlarged30%'
manifest['families']['earth']['field_visible_root_count'] = 10
manifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R2_MANIFEST_COMPLETE', flush=True)
