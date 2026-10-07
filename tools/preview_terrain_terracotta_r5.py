"""Luma-preserving red-brown soil review over the preserved R4 source fields.

No geometry, native cuts, runtime or game changes. Uses the existing rendered
grass/stone coverage passes to apply one shared soil hue adjustment.
"""
from pathlib import Path
import hashlib
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw

from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import font, luma, metrics

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'work/terrain_scale_r4'
SOURCE = ROOT / 'work/mediterranean_rocky_r3'
OUT = ROOT / 'work/terrain_terracotta_r5'
KEYS = ['earth', 'rocky', 'scrub', 'thick_scrub', 'oasis']
DELTA = np.array([16., -4., (4 * .7152 - 16 * .2126) / .0722])


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = json.loads((BASE / 'manifest.json').read_text())
    report = {'state': 'PROPOSED', 'installed': False,
        'baseline_commit': '3e5ef28', 'change': 'Shared exposed-soil hue only',
        'recipe': {'soil_rgb_delta_srgb': DELTA.tolist(), 'luma_weights': [.2126, .7152, .0722],
            'coverage': 'clip(1 - grass_alpha - visible_stone_alpha,0,1)',
            'gamut': 'one common delta scale per pixel, preserving luma before integer rounding'},
        'unchanged': ['geometry', 'lighting', 'coverage targets2/5/25/55/80',
            'grass and stone appearance', 'contrast/sharpening', 'native pixel dimensions'],
        'input_sha256': {'tools/preview_terrain_terracotta_r5.py': sha(Path(__file__)),
            'work/terrain_scale_r4/manifest.json': sha(BASE / 'manifest.json')},
        'families': {}, 'limits': 'Finite source field colour review, not an exported or installed terrain package.'}
    fields = {}
    for key in KEYS:
        path = BASE / f'{key}_native.png'
        assert sha(path) == old['families'][key]['output_sha256']
        source_manifest = ROOT / f'work/mediterranean_rocky_r3_{key}/manifest.json'
        gate = check(json.loads(source_manifest.read_text()))
        rgba = np.array(Image.open(path).convert('RGBA'))
        assert tuple(rgba.shape[:2]) == (256, 512)
        grass_path = SOURCE / f'{key}_grass.png'
        grass = np.array(Image.open(grass_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
        stones = np.zeros_like(grass)
        inputs = [path, grass_path, source_manifest]
        if key != 'earth':
            stone_path = SOURCE / f'{key}_stones_visible.png'
            stones = np.array(Image.open(stone_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
            inputs.append(stone_path)
        soil = np.clip(1 - grass - stones, 0, 1)
        soil[soil <= .001] = 0
        rgb = rgba[:, :, :3].astype(float)
        delta = soil[:, :, None] * DELTA
        scale = np.ones_like(soil)
        for channel in range(3):
            d = delta[:, :, channel]
            capacity = np.where(d > 0, (255 - rgb[:, :, channel]) / np.maximum(d, 1e-9),
                rgb[:, :, channel] / np.maximum(-d, 1e-9))
            scale = np.minimum(scale, capacity)
        revised = np.rint(rgb + delta * scale[:, :, None]).astype(np.uint8)
        assert np.array_equal(revised[soil == 0], rgba[:, :, :3][soil == 0])
        assert np.max(np.abs(luma(revised) - luma(rgb))) <= .51
        made = np.dstack((revised, rgba[:, :, 3]))
        output = OUT / f'{key}_native.png'
        Image.fromarray(made).save(output)
        fields[key] = (rgba, made)
        report['families'][key] = {'output_sha256': sha(output), 'before': metrics(rgb),
            'after': metrics(revised), 'max_luma_rounding_error': float(np.max(np.abs(luma(revised) - luma(rgb)))),
            'fully_exposed_soil_rgb_before': rgb[soil > .95].mean(axis=0).tolist(),
            'fully_exposed_soil_rgb_after': revised[soil > .95].mean(axis=0).tolist(),
            'solid_vegetation_stone_pixels_unchanged': int((soil == 0).sum()), 'unchanged_alpha': True,
            'provenance': gate}
        for p in inputs:
            report['input_sha256'][p.relative_to(ROOT).as_posix()] = sha(p)
    for name, keys in [('earth_hue_comparison', ['earth', 'rocky', 'scrub']),
                       ('grass_hue_comparison', ['thick_scrub', 'oasis'])]:
        board = Image.new('RGB', (1060, 100 + len(keys) * 306), '#716956')
        draw = ImageDraw.Draw(board)
        draw.text((16, 10), 'Current R4 soil / muted terracotta-brown proposal', font=font(24, True), fill='white')
        draw.text((16, 47), 'Same brightness and native pixel scale; grass, rocks and sharp detail preserved.', font=font(17), fill='white')
        for row, key in enumerate(keys):
            for col, image in enumerate(fields[key]):
                x, y = 16 + col * 524, 82 + row * 306
                draw.text((x, y), key.replace('_', ' ').title() + (' - current preview' if col == 0 else ' - red-brown soil'), font=font(19, True), fill='white')
                board.paste(Image.fromarray(image[:, :, :3]), (x, y + 30))
        board.save(OUT / f'{name}.png')
    report['review_sha256'] = {p.name: sha(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    downloads = Path.home() / 'Downloads/Byzantine Soil Terracotta R5'
    downloads.mkdir(parents=True, exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():
            shutil.copy2(path, downloads / path.name)
    print(json.dumps({key: {k: v for k, v in value.items() if k != 'provenance'} for key, value in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
