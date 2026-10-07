"""R11 review and protection checks: smaller Thin/Thick clusters."""
from pathlib import Path
import hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_mediterranean_grass_r2.py'
code = reference.read_text(encoding='utf-8')
for old, new in (
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r11'),
    ('Byzantine Mediterranean Grass R2', 'Byzantine Mediterranean Grass R11'),
    ('Larger, brighter grass over the approved sunny dirt', 'More, smaller grass clusters - same blades and coverage'),
    ("'scrub': (.30, .40)", "'scrub': (.29, .31)"),
    ("'thick_scrub': (.70, .80)", "'thick_scrub': (.59, .61)"),
    ("'oasis': (.95, 1)", "'oasis': (.89, .91)"),
):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
# Resolve each unchanged family's actual recorded root positions.
old = "plants = manifest['placements'][:item['field_root_count']]"
new = "plants = (json.loads((ROOT / item['placements_reference']).read_text())['placements'] if item.get('placements_reference') else manifest['placements'])[:item['field_root_count']]"
assert code.count(old) == 1
code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r11_preview'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r11'
baseline = ROOT / 'work/mediterranean_grass_r8'
manifest = json.loads((out / 'manifest.json').read_text())
old_manifest = json.loads((baseline / 'manifest.json').read_text())
checks = json.loads((out / 'checks.json').read_text())
for field in ('camera', 'lighting', 'grass_material', 'dry_clumps'):
    if field == 'dry_clumps':
        for attribute in ('probability', 'seed_offset', 'palette_srgb'):
            assert manifest[field][attribute] == old_manifest[field][attribute]
    else:
        assert manifest[field] == old_manifest[field], field
for a, b in zip(manifest['placements'], old_manifest['placements']):
    assert a['source'] == b['source'] and a['index'] == b['index']
    assert a['height_native_px'] == b['height_native_px']
assert manifest['changes_from_r7']['per_clump_variation'] == old_manifest['changes_from_r7']['per_clump_variation']
assert manifest['changes_from_r7']['lighter_saturation'] == old_manifest['changes_from_r7']['lighter_saturation']
checks['r8_protection'] = {'plant_heights_source_indices_camera_light_shaders_unchanged': True,
                           'exact_preserved_images': {}}
for name in manifest['changes_from_r8']['copied_unchanged_images']:
    assert (out / name).read_bytes() == (baseline / name).read_bytes(), name
    checks['r8_protection']['exact_preserved_images'][name] = hashlib.sha256((out / name).read_bytes()).hexdigest()

def local_cover(layer):
    alpha = np.array(Image.open(layer).getchannel('A')).astype(float) / 255.
    # Fixed image-space32x32 source-pixel windows; distribution evidence only.
    averages = alpha.reshape(32, 32, 64, 32).mean(axis=(1, 3))
    return {'window_source_px': 32, 'mean': float(averages.mean()), 'std': float(averages.std()),
            'percentiles_10_50_90': np.percentile(averages, [10, 50, 90]).tolist()}

checks['patch_distribution'] = {}
board = Image.new('RGB', (1064, 702), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Thin / Thick: more, smaller clusters', font=scope['title'], fill='white')
draw.text((16, 47), 'R10 - larger patches', font=scope['heading'], fill='white')
draw.text((540, 47), 'R11 - smaller, more numerous clusters', font=scope['heading'], fill='white')
for row, key in enumerate(('scrub', 'thick_scrub')):
    before = local_cover(baseline / f'{key}_grass.png')
    after = local_cover(out / f'{key}_grass.png')
    prior = local_cover(ROOT / 'work/mediterranean_grass_r10' / f'{key}_grass.png')
    # Distribution intensity is not the size check. Verify the actual 3D patch recipe.
    assert manifest['distribution_r11']['patch_count'] == 152
    assert max(manifest['distribution_r11']['patch_radii_metres']) < .426
    assert min(manifest['distribution_r11']['patch_radii_metres']) >= .24
    checks['patch_distribution'][key] = {'r8_even': before, 'r11_smaller_clusters': after, 'r10_larger_clusters': prior}
    y = 112 + row * 290
    draw.text((16, y - 30), {'scrub': 'Thin Scrub', 'thick_scrub': 'Thick Scrub'}[key], font=scope['heading'], fill='white')
    board.paste(Image.open(ROOT / 'work/mediterranean_grass_r10' / f'{key}_native.png'), (16, y))
    board.paste(Image.open(out / f'{key}_native.png'), (540, y))
board.save(out / 'patch_distribution_comparison.png')
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R11'
for name in ('patch_distribution_comparison.png', 'manifest.json', 'checks.json'):
    shutil.copy2(out / name, target / name)
print(json.dumps(checks['patch_distribution'], indent=2))
