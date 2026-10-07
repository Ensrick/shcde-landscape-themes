"""Controlled native-scale R6 review, preserving R5 midtone soil colour.

Softens enhancement near rendered grass, without blurring the source RGB.
Uses real 3D coverage passes; no manually painted masks or game writes.
"""
from pathlib import Path
import hashlib
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw

from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import blur, font, luma, metrics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/terrain_shadow_r6/review'
BASE = ROOT / 'work/terrain_terracotta_r5'
OLD_SOURCE = ROOT / 'work/mediterranean_rocky_r3'
KEYS = ['earth', 'rocky', 'scrub', 'thick_scrub', 'oasis']
HUE = np.array([16., -4., (4 * .7152 - 16 * .2126) / .0722])
RECIPE = {'contrast_gain': 1.16, 'contrast_pivot': 155,
          'fine_gain_bare_soil': 1.6, 'fine_gain_near_grass': 1.,
          'local_gain_bare_soil': .9, 'local_gain_near_grass': .4,
          'detail_cap_bare_soil': 32., 'detail_cap_near_grass': 20.,
          'fine_sigma': .65, 'local_sigma': 3., 'filter_boundary': 'reflect',
          'near_grass': 'clip(grass_alpha + 2*blur(grass_alpha,.65),0,1)',
          'soil_rgb_offset': [-35., -30., -23.], 'soil_hue_delta': HUE.tolist(),
          'shade_grade_weight': 'clip((finished_luma-60)/65,0,1)',
          'physical_lighting_changed': False, 'source_rgb_blurred': False}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def grade(rgb, grass, stones):
    y = luma(rgb)
    near = np.clip(grass + 2 * blur(grass, .65), 0, 1)
    fine = y - blur(y, .65)
    weight = np.clip((np.abs(fine) - .8) / 1.6, 0, 1)
    local = y - blur(y, 3.)
    cap = 32 - 12 * near
    detail = np.clip((1.6 - .6 * near) * fine * weight + (.9 - .5 * near) * local, -cap, cap)
    tone = .16 * (y - 155) - 8 * (1 - grass)
    rgb = np.clip(np.rint(rgb.astype(float) + (tone + detail)[:, :, None]), 0, 255)
    soil = np.clip(1 - grass - stones, 0, 1)
    shade_weight = np.clip((luma(rgb) - 60) / 65, 0, 1)
    rgb += soil[:, :, None] * shade_weight[:, :, None] * np.array([-35., -30., -23.])
    # Preserve the author's R5 muted red-brown hue; a common gamut factor avoids
    # independent channel clipping and keeps this hue delta luma-neutral.
    delta = soil[:, :, None] * HUE
    scale = np.ones_like(soil)
    for channel in range(3):
        d = delta[:, :, channel]
        capacity = np.where(d > 0, (255 - rgb[:, :, channel]) / np.maximum(d, 1e-9),
                            rgb[:, :, channel] / np.maximum(-d, 1e-9))
        scale = np.minimum(scale, capacity)
    return np.clip(np.rint(rgb + delta * scale[:, :, None]), 0, 255).astype(np.uint8)


def make(key, variant, report):
    if variant == 'finish_only':
        source = OLD_SOURCE
        manifest = ROOT / f'work/mediterranean_rocky_r3_{key}/manifest.json'
    else:
        source = ROOT / f'work/terrain_shadow_r6/{variant}_src'
        manifest = ROOT / f'work/terrain_shadow_r6/{variant}_src_{key}/manifest.json'
    data = json.loads(manifest.read_text())
    gate = check(data)
    inputs = [manifest, source / f'{key}_render.png', source / f'{key}_grass.png']
    image = Image.open(inputs[1]).convert('RGBA')
    assert image.size == (2048, 1024) and image.getchannel('A').getextrema() == (255, 255)
    rgba = np.array(image.resize((512, 256), Image.Resampling.LANCZOS))
    grass = np.array(Image.open(inputs[2]).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
    stones = np.zeros_like(grass)
    stone_path = source / f'{key}_stones_visible.png'
    if stone_path.exists():
        inputs.append(stone_path)
        stones = np.array(Image.open(stone_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
    target = {'earth': .02, 'rocky': .10 if variant != 'finish_only' else .05,
              'scrub': .25, 'thick_scrub': .55, 'oasis': .80}[key]
    measured = data['coverage_calibration'][key][-1]['projected_alpha_cover']
    assert abs(measured - target) <= .005
    raw_dark = float((luma(rgba[:, :, :3]) < 55).mean())
    revised = grade(rgba[:, :, :3], grass, stones)
    rgba[:, :, :3] = revised
    path = OUT / f'{key}_{variant}_native.png'
    Image.fromarray(rgba).save(path)
    base_path = BASE / f'{key}_native.png'
    baseline = np.array(Image.open(base_path).convert('RGB'))
    inputs.append(base_path)
    assert sha(base_path) == json.loads((BASE / 'manifest.json').read_text())['families'][key]['output_sha256']
    stone_data = data.get('stones') or {}
    entry = {'provenance': gate, 'output_sha256': sha(path), 'alpha_opaque': bool(np.all(rgba[:, :, 3] == 255)),
             'target_grass_cover': target, 'measured_grass_cover': measured,
             'visible_stone_alpha_fraction': float(stones.mean()),
             'grass_axes_relative_to_r4': data.get('grass_axes_from_r4', [1, 1, 1]),
             'uniform_grass_base_scale_from_installed': 1.25,
             'rendered_stone_count': stone_data.get('rendered_root_count', stone_data.get('field_root_count', 0)),
             'stone_size_mix': stone_data.get('selection_size_mix'),
             'baseline_metrics': metrics(baseline), 'revised_metrics': metrics(revised),
             'baseline_dark_pixel_fraction': float((luma(baseline) < 55).mean()),
             'raw_dark_pixel_fraction': raw_dark,
             'revised_dark_pixel_fraction': float((luma(revised) < 55).mean())}
    if variant == 'standard':
        assert entry['rendered_stone_count'] == {'earth': 48, 'rocky': 600}[key]
    report['families'][f'{key}_{variant}'] = entry
    for p in inputs:
        report['input_sha256'][p.relative_to(ROOT).as_posix()] = sha(p)
    return baseline, revised


def board(name, title, subtitle, rows, crop=False):
    columns = len(rows[0][1])
    height = 192 if crop else 256
    step = height + 49
    image = Image.new('RGB', (16 + columns * 524, 84 + len(rows) * step), '#716956')
    draw = ImageDraw.Draw(image)
    draw.text((16, 8), title, font=font(24, True), fill='white')
    draw.text((16, 45), subtitle, font=font(17), fill='white')
    for row, (key, values) in enumerate(rows):
        for column, (label, pixels) in enumerate(values):
            x, y = 16 + column * 524, 82 + row * step
            draw.text((x, y), f'{key}: {label}', font=font(18, True), fill='white')
            view = Image.fromarray(pixels)
            if crop:
                view = view.crop((128, 80, 384, 176)).resize((512, 192), Image.Resampling.NEAREST)
            image.paste(view, (x, y + 29))
    image.save(OUT / f'{name}.png')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
              'installed_version_unchanged': '0.2.7', 'recipe': RECIPE,
              'input_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in
                  [Path(__file__), ROOT / 'tools/finish_mediterranean_terrain_r2.py',
                   ROOT / 'tools/check_asset_provenance.py']},
              'families': {},
              'limits': 'Finite review fields. Reflected outer boundaries require production overscan. No mixed tile joins, marsh routing, native cuts or game testing performed.'}
    finished = {key: make(key, 'finish_only', report) for key in KEYS}
    ground = {key: make(key, 'standard', report) for key in ['earth', 'rocky']}
    slender = make('scrub', 'slender', report)
    board('grass_finish_comparison', 'Grass: previous preview / gentler detail enhancement',
          'Identical geometry, coverage and native scale. Soil hue retained; no source-image blur.',
          [(name, [('R5', finished[key][0]), ('softer finish', finished[key][1])])
           for key, name in [('scrub', 'Thin 25%'), ('thick_scrub', 'Thick 55%'), ('oasis', 'Oasis 80%')]])
    board('earth_rocky_comparison', 'Earth and Rocky: previous preview / revised scatter',
          'Same native pixel scale. Earth: a few stones. Rocky: fewer stones and more grass.',
          [('Earth 2%', [('R5', ground['earth'][0]), ('48 scattered stones', ground['earth'][1])]),
           ('Rocky', [('R5: 5% grass, 992 stones', ground['rocky'][0]), ('10% grass, 600 stones', ground['rocky'][1])])])
    board('grass_shape_comparison', 'Thin grass shape trial: same 25% projected coverage',
          'Native scale; trial tufts are 20% taller and 10% narrower. Common 3D lighting unchanged.',
          [('Thin', [('R5', finished['scrub'][0]), ('softer finish', finished['scrub'][1]), ('softer, slender tufts', slender[1])])])
    board('grass_detail_2x', 'Matched grass crops: identical 2x pixel enlargement',
          'Each column is the same 256x96-pixel region; nearest-neighbour enlargement, no smoothing.',
          [('Thin', [('R5', finished['scrub'][0]), ('softer finish', finished['scrub'][1]), ('slender trial', slender[1])])], crop=True)
    report['review_sha256'] = {p.name: sha(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    downloads = Path.home() / 'Downloads/Byzantine Terrain Shadow R6'
    downloads.mkdir(parents=True, exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():
            shutil.copy2(path, downloads / path.name)
    print(json.dumps({k: {n: v for n, v in d.items() if n != 'provenance'} for k, d in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
