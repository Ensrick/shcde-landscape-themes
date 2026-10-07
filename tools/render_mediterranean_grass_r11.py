"""R11: more numerous smaller Thin/Thick clusters, unchanged R8 blade size, shaders and cover targets.

Reuse unchanged Earth/Oasis proof images explicitly; render changed families.
"""
from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r8.py'
code = reference.read_text(encoding='utf-8')

def replace(old, new, count=1):
    global code
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)

# Keep R8's scatter cache and R7 provenance; change only output and active families.
replace("\"'work/mediterranean_grass_r8'\"", "\"'work/mediterranean_grass_r11'\"")
replace("out = ROOT / 'work/mediterranean_grass_r8'", "out = ROOT / 'work/mediterranean_grass_r11'")
replace("[('earth', 'Almost bare', .15), ('scrub', 'Thin', 32), ('thick_scrub', 'Medium', 81.828125), ('oasis', 'Thick', 204)]",
        "[('scrub', 'Thin', 34), ('thick_scrub', 'Medium', 88)]")
replace("manifest['families']['earth']['field_visible_root_count'] = 10\nmanifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'", "")

# Weighted sampling without replacement on the existing fine periodic field.
# Smooth periodic patches; no per-tile centres, edge margins, or density rows.
patch_code = '''points = cache['points']
import numpy as np
candidate_points = np.asarray(points, dtype=np.float64)
patch_rng = np.random.default_rng(26090609)
# Spread centres without a grid, so small patches do not merge into big islands.
centre_points = []
for _ in range(152):
    options = patch_rng.uniform(0., 16., (32, 2))
    if centre_points:
        delta = np.abs(options[:, None, :] - np.asarray(centre_points)[None, :, :])
        delta = np.minimum(delta, 16. - delta)
        nearest_squared = np.sum(delta * delta, axis=2).min(axis=1)
        centre_points.append(options[int(np.argmax(nearest_squared))].tolist())
    else:
        centre_points.append(options[0].tolist())
centres = np.asarray(centre_points)
radii = patch_rng.uniform(.24, .425, 152)
weights = np.full(len(points), .18, dtype=np.float64)
for centre, radius in zip(centres, radii):
    delta = np.abs(candidate_points - centre)
    delta = np.minimum(delta, 16. - delta)
    weights += np.exp(-np.sum(delta * delta, axis=1) / (2. * radius * radius))
# Mix normalized patch density equally with uniform density.
weights = .5 + .5 * weights / weights.mean()
priority = -np.log(np.maximum(patch_rng.random(len(points)), 1e-12)) / weights
order = np.argsort(priority, kind='stable')
points = candidate_points[order].tolist()
patch_record = {'seed': 26090609, 'period_metres': 16, 'patch_centres': centres.tolist(),
                'centre_method': 'periodic best of32 candidates, no grid', 'patch_count': 152,
                'patch_radii_metres': radii.tolist(), 'background_weight': .18, 'normalized_patch_strength': .50,
                'method': 'periodic Gaussian density; exponential weighted sampling without replacement',
                'candidate_indices': order.tolist(), 'tile_inset': False}
'''
replace("points = cache['points']", patch_code)

# The original source is checked by R8; include this wrapper and R8 in provenance.
scope = {'__file__': str(Path(__file__)), '__name__': 'r11_r8_renderer'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r11'
baseline = ROOT / 'work/mediterranean_grass_r8'
manifest = json.loads((out / 'manifest.json').read_text())
old = json.loads((baseline / 'manifest.json').read_text())
manifest['input_sha256'][str(reference.relative_to(ROOT))] = hashlib.sha256(reference.read_bytes()).hexdigest()
for key in ('earth', 'oasis'):
    manifest['families'][key] = dict(old['families'][key])
    manifest['families'][key]['placements_reference'] = 'work/mediterranean_grass_r8/manifest.json'
    manifest['dry_clumps']['counts'][key] = old['dry_clumps']['counts'][key]
    for suffix in ('render', 'grass'):
        source = baseline / f'{key}_{suffix}.png'
        shutil.copy2(source, out / source.name)
        manifest['input_sha256'][str(source.relative_to(ROOT))] = hashlib.sha256(source.read_bytes()).hexdigest()
manifest['input_sha256']['work/mediterranean_grass_r8/manifest.json'] = hashlib.sha256((baseline / 'manifest.json').read_bytes()).hexdigest()
manifest['families'] = {key: manifest['families'][key] for key in ('earth', 'scrub', 'thick_scrub', 'oasis')}
manifest['distribution_r11'] = scope['scope']['patch_record']
manifest['scatter']['prefix_density'] = True
manifest['scatter']['method_r11'] = 'cluster-ranked R8 candidates; Thin/Thick only'
manifest['changes_from_r8'] = {'changed': ['scrub placement', 'thick_scrub placement', 'counts calibrated to alpha cover'],
    'unchanged': ['plant dimensions', 'all 3D plant shaders', 'sunny soil', 'camera', 'light', 'Earth images', 'Oasis images'],
    'copied_unchanged_images': ['earth_render.png', 'earth_grass.png', 'oasis_render.png', 'oasis_grass.png'],
    'size_multiplier': 1., 'targets': {'scrub': .30, 'thick_scrub': .60}}
manifest['changes_from_r7']['retained'] = 'R8 dimensions, shaders, dry seed, source maps, soil, camera, light; R7 positions are NOT retained in changed families'
manifest['changes_from_r7']['changes'] = 'R11 changes Thin/Thick placement only, recalibrates counts; Earth/Oasis copied unchanged from R8'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R11_MANIFEST_COMPLETE', flush=True)
