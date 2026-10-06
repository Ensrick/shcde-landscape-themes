"""Compose actual Cycles and native-scale proofs; never recolour sprites."""
from pathlib import Path
import hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/mediterranean_grass_r1'
manifest = json.loads((OUT / 'manifest.json').read_text())
for path, digest in manifest['input_sha256'].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
font_dir = Path(__import__('os').environ.get('WINDIR', '/')) / 'Fonts'
def font(name, size):
    path = font_dir / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)
title, heading, text = font('segoeuib.ttf', 25), font('segoeuib.ttf', 21), font('segoeui.ttf', 18)
board = Image.new('RGB', (1584, 754), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Shared sunny dirt + existing grass: coverage comparison', font=title, fill='white')
draw.text((16, 43), 'Same grass size, material, soil and lighting in every column. Preview only.', font=text, fill='white')
checks = {'state': 'PROPOSED', 'installed': False, 'input_hashes_pass': True, 'families': {}}
coverage = []
for column, (key, item) in enumerate(manifest['families'].items()):
    image = Image.open(OUT / f'{key}_render.png').convert('RGB')
    layer = Image.open(OUT / f'{key}_grass.png').convert('RGBA')
    assert image.size == layer.size == (2048, 1024)
    native = image.resize((512, 256), Image.Resampling.LANCZOS)
    native.save(OUT / f'{key}_native.png')
    x = 16 + 524 * column
    draw.text((x, 81), f"{item['label']} — {key.replace('_', ' ').title()}", font=heading, fill='white')
    board.paste(native, (x, 113))
    draw.text((x, 382), 'Detail: actual high-resolution render pixels', font=text, fill='white')
    detail = image.crop((768, 384, 1280, 688))
    detail.save(OUT / f'{key}_detail.png')
    board.paste(detail, (x, 414))
    mask = np.array(layer.getchannel('A')).astype(float) / 255
    mean = float(mask.mean())
    coverage.append(mean)
    plants = manifest['placements'][:item['field_root_count']]
    heights = [p['height_native_px'] for p in plants]
    checks['families'][key] = {
        'nominal_clumps_per_tile': item['clumps_per_tile_average'],
        'projected_grass_alpha_coverage': mean,
        'height_native_px_range': [min(heights), max(heights)],
        'native_size': list(native.size),
    }
assert coverage[0] < coverage[1] < coverage[2], coverage
before = np.array(Image.open(ROOT / 'work/dirt_sunny_r5/sunny_sharp.png').convert('RGB')).astype(int)
control = np.array(Image.open(OUT / 'soil_control.png').convert('RGB')).astype(int)
delta = np.abs(before - control)
checks['soil_control_vs_approved_r5'] = {'max_channel_delta': int(delta.max()), 'mean_channel_delta': float(delta.mean())}
assert delta.mean() < .1, 'Approved soil changed in this renderer'
draw.text((16, 728), 'No painted grass base: density increases over the same flat Dirt PBR material.', font=text, fill='white')
board.save(OUT / 'three_grass_densities.png')
(OUT / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R1'
target.mkdir(parents=True, exist_ok=True)
for filename in ('three_grass_densities.png', 'checks.json'):
    shutil.copy2(OUT / filename, target / filename)
for key in manifest['families']:
    for suffix in ('render', 'native', 'detail'):
        shutil.copy2(OUT / f'{key}_{suffix}.png', target / f'{key}_{suffix}.png')
print(json.dumps(checks, indent=2))
