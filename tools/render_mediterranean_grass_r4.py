"""R4: Thin50/Thick78/Oasis90 percent cover, slightly brighter/warmer grass."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r2.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r4', 2),
    ('(48, 82, 17)', '(77, 102, 17)', 1),
    ('(94, 147, 35)', '(140, 174, 36)', 1),
    ('(145, 188, 63)', '(184, 214, 65)', 1),
    ('(182, 206, 98)', '(214, 230, 99)', 1),
    ('range(65 * 256)', 'range(37 * 256)', 1),
    ("('scrub', 'Thin', 7)", "('scrub', 'Thin', 11)", 1),
    ("('oasis', 'Thick', 65)", "('oasis', 'Thick', 37)", 1),
    ('MEDITERRANEAN_GRASS_R2_COMPLETE', 'MEDITERRANEAN_GRASS_R4_COMPLETE', 1),
    ('R2_MANIFEST_COMPLETE', 'R4_PARENT_MANIFEST_COMPLETE', 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r4_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r4'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r3'] = {
    'grass_palette': 'slightly brighter and warmer yellow-green',
    'coverage_targets': {'earth': 'almost none', 'scrub': .50, 'thick_scrub': .78, 'oasis': .90},
    'retained': 'size, source meshes/maps, placement sequence, Earth tufts, soil, camera, lighting, finishing',
}
manifest['changes_from_r1']['coverage_targets'] = {'earth': 'almost none', 'scrub': [.49, .51], 'thick_scrub': [.77, .79], 'oasis': [.89, .91]}
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R4_MANIFEST_COMPLETE', flush=True)
