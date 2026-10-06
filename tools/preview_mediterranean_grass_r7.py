"""R7 review: smaller blades and lighter dry clumps; target30/60/90 cover."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_mediterranean_grass_r2.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r7', 1),
    ('Byzantine Mediterranean Grass R2', 'Byzantine Mediterranean Grass R7', 1),
    ('Larger, brighter grass over the approved sunny dirt', 'Grass 30 / 60 / 90: smaller blades and lighter dry clumps', 1),
    ("'scrub': (.30, .40)", "'scrub': (.29, .31)", 1),
    ("'thick_scrub': (.70, .80)", "'thick_scrub': (.59, .61)", 1),
    ("'oasis': (.95, 1)", "'oasis': (.89, .91)", 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r7_preview_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out, old_out = ROOT / 'work/mediterranean_grass_r7', ROOT / 'work/mediterranean_grass_r6'
new = json.loads((out / 'manifest.json').read_text())
old = json.loads((old_out / 'manifest.json').read_text())
assert len(new['placements']) >= len(old['placements'])
for a, b in zip(new['placements'], old['placements']):
    assert a['index'] == b['index'] and a['source'] == b['source'] and a['root'] == b['root']
    assert abs(a['height_native_px'] - .85 * b['height_native_px']) < 1e-8

assert new['camera'] == old['camera'] and new['lighting'] == old['lighting']
assert new['grass_material']['luminance_palette_srgb'] == old['grass_material']['luminance_palette_srgb']
assert new['scatter'] == old['scatter']
assert new['dry_clumps']['seed_offset'] == old['dry_clumps']['seed_offset']
assert new['changes_from_r6']['per_clump_variation'] == old['changes_from_r5']['per_clump_variation']
assert new['changes_from_r6']['lighter_saturation'] == old['changes_from_r5']['lighter_saturation']
checks = json.loads((out / 'checks.json').read_text())
checks['dry_clumps'] = new['dry_clumps']
checks['r6_comparison'] = {'identical_root_prefix_camera_light_base_palette': True, 'size_ratio_from_r6': .85,
                         'scatter_seed_and_rules_unchanged': True, 'density_counts_recalibrated_from_alpha': True,
                         'living_green_parameters_and_dry_selection_seed_unchanged': True}
checks['optional_native_sharpen'] = {'radius_pixels': .6, 'percent': 35, 'threshold': 2,
                                    'mask': 'automatic isolated 3D grass alpha; no manually painted mask',
                                    'author_review_pending': True, 'families': {}}
board = Image.new('RGB', (1064, 988), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Optional finishing: current / gentle grass sharpening', font=scope['title'], fill='white')
draw.text((16, 47), 'Current native proof', font=scope['heading'], fill='white')
draw.text((540, 47), 'Light finishing candidate', font=scope['heading'], fill='white')
for key in new['families']:
    native = Image.open(out / f'{key}_native.png').convert('RGB')
    alpha = Image.open(out / f'{key}_grass.png').getchannel('A').resize(native.size, Image.Resampling.LANCZOS)
    filtered = native.filter(ImageFilter.UnsharpMask(radius=.6, percent=35, threshold=2))
    finished = Image.composite(filtered, native, alpha)
    finished.save(out / f'{key}_native_sharp.png')
    a, b, mask = np.array(native), np.array(finished), np.array(alpha)
    assert np.array_equal(a[mask == 0], b[mask == 0]), 'Finish changed pixels outside vegetation'
    checks['optional_native_sharpen']['families'][key] = {
        'nonvegetation_pixels_unchanged': True,
        'mean_absolute_channel_difference': float(np.abs(a.astype(float) - b).mean()),
    }
    if key != 'earth':
        row = ('scrub', 'thick_scrub', 'oasis').index(key)
        y = 112 + row * 290
        draw.text((16, y - 30), key.replace('_', ' ').title(), font=scope['heading'], fill='white')
        board.paste(native, (16, y))
        board.paste(finished, (540, y))
board.save(out / 'optional_sharpening.png')
# Oasis retains identical plants, making a same-density colour comparison.
compare = Image.new('RGB', (1064, 380), '#716956')
d = ImageDraw.Draw(compare)
d.text((16, 10), 'Oasis - smaller blades, lighter dry clumps, 90% target', font=scope['title'], fill='white')
d.text((16, 50), 'R6 - previous', font=scope['heading'], fill='white')
d.text((540, 50), 'R7 - smaller blades + lighter dry clumps', font=scope['heading'], fill='white')
compare.paste(Image.open(old_out / 'oasis_native.png'), (16, 95))
compare.paste(Image.open(out / 'oasis_native.png'), (540, 95))
compare.save(out / 'oasis_tone_variation.png')
comparison = Image.new('RGB', (1064, 988), '#716956')
cd = ImageDraw.Draw(comparison)
cd.text((16, 10), 'R7 - smaller blades and lighter dry clumps', font=scope['title'], fill='white')
cd.text((16, 47), 'R6 - previous', font=scope['heading'], fill='white')
cd.text((540, 47), 'R7 - smaller blades + lighter dry clumps', font=scope['heading'], fill='white')
for row, key in enumerate(('scrub', 'thick_scrub', 'oasis')):
    y = 112 + row * 290
    cd.text((16, y - 30), key.replace('_', ' ').title(), font=scope['heading'], fill='white')
    comparison.paste(Image.open(old_out / f'{key}_native.png'), (16, y))
    comparison.paste(Image.open(out / f'{key}_native.png'), (540, y))
comparison.save(out / 'plant_material_comparison.png')
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R7'
for name in ('optional_sharpening.png', 'oasis_tone_variation.png', 'plant_material_comparison.png', 'checks.json', 'manifest.json'):
    shutil.copy2(out / name, target / name)
for key in new['families']:
    shutil.copy2(out / f'{key}_native_sharp.png', target / f'{key}_native_sharp.png')
print(json.dumps({'r6_comparison': checks['r6_comparison'], 'optional_native_sharpen': checks['optional_native_sharpen']}, indent=2))
