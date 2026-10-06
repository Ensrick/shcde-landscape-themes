"""R4 coverage proof and R3/R4 comparison; shader colour changes stay in 3D."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_mediterranean_grass_r2.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ('work/mediterranean_grass_r2', 'work/mediterranean_grass_r4', 1),
    ('Byzantine Mediterranean Grass R2', 'Byzantine Mediterranean Grass R4', 1),
    ('Larger, brighter grass over the approved sunny dirt', 'Warmer grass: Thin 50%, Thick 78%, Oasis 90%', 1),
    ("'scrub': (.30, .40)", "'scrub': (.49, .51)", 1),
    ("'thick_scrub': (.70, .80)", "'thick_scrub': (.77, .79)", 1),
    ("'oasis': (.95, 1)", "'oasis': (.89, .91)", 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'r4_preview_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out, old_out = ROOT / 'work/mediterranean_grass_r4', ROOT / 'work/mediterranean_grass_r3'
new = json.loads((out / 'manifest.json').read_text())
old = json.loads((old_out / 'manifest.json').read_text())
assert new['placements'] == old['placements'][:len(new['placements'])]
assert new['lighting'] == old['lighting'] and new['camera'] == old['camera']
assert new['families']['thick_scrub'] == old['families']['thick_scrub']
assert new['families']['earth'] == old['families']['earth']
checks = json.loads((out / 'checks.json').read_text())
checks['r3_comparison'] = {'identical_placement_prefix_camera_lighting': True,
                         'unchanged_thick_and_earth_density': True}
# Thick Scrub has exactly the same plants: it isolates the colour refinement.
before = np.array(Image.open(old_out / 'thick_scrub_grass.png').convert('RGBA')).astype(float)
after = np.array(Image.open(out / 'thick_scrub_grass.png').convert('RGBA')).astype(float)
mask = (before[:, :, 3] > 192) & (after[:, :, 3] > 192)
a, b = before[mask, :3].mean(axis=0), after[mask, :3].mean(axis=0)
Y = np.array([.2126, .7152, .0722])
checks['r3_comparison']['matched_thick_grass_brightness_ratio'] = float((b @ Y) / (a @ Y))
checks['r3_comparison']['red_green_before_after'] = [float(a[0] / a[1]), float(b[0] / b[1])]
assert (b @ Y) > (a @ Y) and b[0] / b[1] > a[0] / a[1]
board = Image.new('RGB', (1064, 988), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Previous / adjusted coverage and warmer grass', font=scope['title'], fill='white')
draw.text((16, 47), 'R3 - previous', font=scope['heading'], fill='white')
draw.text((540, 47), 'R4 - updated', font=scope['heading'], fill='white')
for row, key in enumerate(('scrub', 'thick_scrub', 'oasis')):
    y = 112 + row * 290
    draw.text((16, y - 30), key.replace('_', ' ').title(), font=scope['heading'], fill='white')
    board.paste(Image.open(old_out / f'{key}_native.png'), (16, y))
    board.paste(Image.open(out / f'{key}_native.png'), (540, y))
board.save(out / 'coverage_colour_before_after.png')
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R4'
for name in ('coverage_colour_before_after.png', 'checks.json'):
    shutil.copy2(out / name, target / name)
print(json.dumps(checks['r3_comparison'], indent=2))
