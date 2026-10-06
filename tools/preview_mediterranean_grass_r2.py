"""Inspect corrected coverage and compose three grass fields + separate Earth."""
from pathlib import Path
import hashlib, json, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/mediterranean_grass_r2'
manifest = json.loads((OUT / 'manifest.json').read_text())
for path, digest in manifest['input_sha256'].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
font_dir = Path(os.environ.get('WINDIR', '/')) / 'Fonts'
def font(name, size):
    path = font_dir / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)
title, heading, text = font('segoeuib.ttf', 25), font('segoeuib.ttf', 21), font('segoeui.ttf', 18)
board = Image.new('RGB', (1584, 754), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Larger, brighter grass over the approved sunny dirt', font=title, fill='white')
draw.text((16, 43), 'Native-scale fields above; actual source-render closeups below. Preview only.', font=text, fill='white')
checks = {'state': 'PROPOSED', 'installed': False, 'input_hashes_pass': True,
          'coverage_metric': 'isolated grass alpha averaged over camera field, not root count', 'families': {}}
for key, item in manifest['families'].items():
    image = Image.open(OUT / f'{key}_render.png').convert('RGB')
    layer = Image.open(OUT / f'{key}_grass.png').convert('RGBA')
    assert image.size == layer.size == (2048, 1024)
    native = image.resize((512, 256), Image.Resampling.LANCZOS)
    native.save(OUT / f'{key}_native.png')
    detail = image.crop((768, 384, 1280, 688))
    detail.save(OUT / f'{key}_detail.png')
    rgba = np.array(layer).astype(float)
    coverage = float(rgba[:, :, 3].mean() / 255)
    solid_rgb = rgba[rgba[:, :, 3] > 192, :3]
    plants = manifest['placements'][:item['field_root_count']]
    if key == 'earth':
        plants = [p for p in plants if p['index'] % 4 == 1]
    heights = [p['height_native_px'] for p in plants]
    checks['families'][key] = {
        'projected_alpha_coverage': coverage,
        'height_native_px_range': [min(heights), max(heights)],
        'grass_mean_luma': float((solid_rgb @ np.array([.2126, .7152, .0722])).mean()) if len(solid_rgb) else 0,
        'rendered_field_root_count': len(plants), 'native_size': list(native.size),
    }
    if key != 'earth':
        x = 16 + 524 * ('scrub', 'thick_scrub', 'oasis').index(key)
        name = {'scrub': 'Thin Scrub', 'thick_scrub': 'Thick Scrub', 'oasis': 'Oasis'}[key]
        draw.text((x, 81), f'{name} — {coverage:.0%} coverage', font=heading, fill='white')
        board.paste(native, (x, 113))
        draw.text((x, 382), 'Detail: actual high-resolution render pixels', font=text, fill='white')
        board.paste(detail, (x, 414))
for key, limits in {'earth': (0, .02), 'scrub': (.30, .40), 'thick_scrub': (.70, .80), 'oasis': (.95, 1)}.items():
    value = checks['families'][key]['projected_alpha_coverage']
    checks['families'][key]['target_range'] = list(limits)
    checks['families'][key]['target_pass'] = limits[0] <= value <= limits[1]
before = np.array(Image.open(ROOT / 'work/dirt_sunny_r5/sunny_sharp.png').convert('RGB')).astype(int)
control = np.array(Image.open(OUT / 'soil_control.png').convert('RGB')).astype(int)
delta = np.abs(before - control)
checks['soil_control_vs_approved_r5'] = {'max_channel_delta': int(delta.max()), 'mean_channel_delta': float(delta.mean())}
assert delta.mean() < .1, 'Approved soil changed'
draw.text((16, 728), 'Same green material across all three. Earth stays almost bare (separate preview).', font=text, fill='white')
board.save(OUT / 'three_grass_densities.png')
earth_board = Image.new('RGB', (1056, 410), '#716956')
ed = ImageDraw.Draw(earth_board)
ed.text((16, 12), 'Earth — approved dirt with only occasional small grass tufts', font=title, fill='white')
ed.text((16, 56), 'Native game scale', font=text, fill='white')
earth_board.paste(Image.open(OUT / 'earth_native.png'), (16, 91))
ed.text((540, 56), 'Actual render detail', font=text, fill='white')
earth_board.paste(Image.open(OUT / 'earth_detail.png'), (540, 91))
earth_board.save(OUT / 'almost_bare_earth.png')
(OUT / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R2'
target.mkdir(parents=True, exist_ok=True)
for filename in ('three_grass_densities.png', 'almost_bare_earth.png', 'checks.json'):
    shutil.copy2(OUT / filename, target / filename)
for key in manifest['families']:
    for suffix in ('render', 'native', 'detail'):
        shutil.copy2(OUT / f'{key}_{suffix}.png', target / f'{key}_{suffix}.png')
print(json.dumps(checks, indent=2))
assert all(item['target_pass'] for item in checks['families'].values()), 'Coverage requires another density adjustment'
