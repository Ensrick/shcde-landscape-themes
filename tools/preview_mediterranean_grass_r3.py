"""R3 native/render comparison and evidence that only grass colour changed."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_mediterranean_grass_r2.py'
code = reference.read_text(encoding='utf-8')
for old, new, count in (
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r3', 1),
    ('Byzantine Mediterranean Grass R2', 'Byzantine Mediterranean Grass R3', 1),
    ('Larger, brighter grass over the approved sunny dirt', 'Warmer yellow-green grass, slightly brighter', 1),
):
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r3_preview_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r3'
old_out = ROOT / 'work/mediterranean_grass_r2'
new = json.loads((out / 'manifest.json').read_text())
old = json.loads((old_out / 'manifest.json').read_text())
assert new['placements'] == old['placements']
assert new['families'] == old['families']
assert new['lighting'] == old['lighting']
assert new['camera'] == old['camera']
checks = json.loads((out / 'checks.json').read_text())
checks['r2_comparison'] = {'identical_placements_families_camera_lighting': True, 'families': {}}
board = Image.new('RGB', (1064, 988), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Grass colour only: previous / warmer and brighter', font=scope['title'], fill='white')
draw.text((16, 47), 'R2 — previous', font=scope['heading'], fill='white')
draw.text((540, 47), 'R3 — yellow-green sunlight', font=scope['heading'], fill='white')
for row, key in enumerate(('scrub', 'thick_scrub', 'oasis')):
    y = 112 + row * 290
    draw.text((16, y - 30), key.replace('_', ' ').title(), font=scope['heading'], fill='white')
    board.paste(Image.open(old_out / f'{key}_native.png'), (16, y))
    board.paste(Image.open(out / f'{key}_native.png'), (540, y))
    old_layer = np.array(Image.open(old_out / f'{key}_grass.png').convert('RGBA')).astype(float)
    new_layer = np.array(Image.open(out / f'{key}_grass.png').convert('RGBA')).astype(float)
    alpha_delta = float(np.abs(old_layer[:, :, 3] - new_layer[:, :, 3]).mean())
    mask = (old_layer[:, :, 3] > 192) & (new_layer[:, :, 3] > 192)
    before = old_layer[mask, :3].mean(axis=0)
    after = new_layer[mask, :3].mean(axis=0)
    weights = np.array([.2126, .7152, .0722])
    coverage_delta = abs(float(old_layer[:, :, 3].mean() - new_layer[:, :, 3].mean())) / 255
    entry = {'mean_alpha_delta_255': alpha_delta, 'coverage_delta': coverage_delta,
             'matched_grass_mean_rgb_before': before.tolist(), 'matched_grass_mean_rgb_after': after.tolist(),
             'brightness_ratio': float((after @ weights) / (before @ weights)),
             'red_to_green_before': float(before[0] / before[1]),
             'red_to_green_after': float(after[0] / after[1])}
    # Cycles mix/translucent paths show small stochastic per-pixel alpha
    # differences when their colour changes. Check both normalized image
    # difference and total coverage; do not demand byte-identical noisy alpha.
    assert alpha_delta / 255 < .003, 'Grass alpha image changed substantially'
    assert coverage_delta < .0001, 'Grass coverage changed'
    assert entry['brightness_ratio'] > 1.02, 'Grass did not brighten'
    assert entry['red_to_green_after'] > entry['red_to_green_before'], 'Grass did not warm towards yellow'
    checks['r2_comparison']['families'][key] = entry
board.save(out / 'grass_colour_before_after.png')
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R3'
for name in ('grass_colour_before_after.png', 'checks.json'):
    shutil.copy2(out / name, target / name)
print(json.dumps(checks['r2_comparison'], indent=2))
