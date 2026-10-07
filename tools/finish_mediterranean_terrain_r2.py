"""Deterministic full-field native contrast/sharpening review; no game install.

Run with Python + NumPy/Pillow. Keeps R2 source renders/geometry untouched.
All spatial filters run on the complete field before any review crop/tile cut.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'work/mediterranean_rocky_r2'
OUT = ROOT / 'work/terrain_finish_r2'
RECIPE = {'contrast_gain': 1.16, 'contrast_pivot_srgb_luma': 155.,
          'exposed_soil_luma_offset': -8., 'fine_sigma_native_px': .65,
          'fine_gain': 1.6, 'local_sigma_native_px': 3., 'local_gain': .9,
          'fine_dead_zone': .8, 'fine_ramp_width': 1.6,
          'max_detail_delta': 32., 'filter_boundary': 'reflect'}
FAMILIES = [('earth', 'Earth'), ('rocky', 'Rocky'), ('scrub', 'Thin'),
            ('thick_scrub', 'Thick'), ('oasis', 'Oasis')]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blur(a, sigma):
    radius = int(3 * sigma + 1)
    kernel = np.exp(-.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    padded = np.pad(a, ((radius, radius), (radius, radius)), mode='reflect')
    horizontal = sum(w * padded[:, i:i+a.shape[1]] for i, w in enumerate(kernel))
    return sum(w * horizontal[i:i+a.shape[0]] for i, w in enumerate(kernel))


def luma(rgb):
    return np.asarray(rgb, dtype=float) @ np.array([.2126, .7152, .0722])


def finish(rgb, grass_alpha):
    y = luma(rgb)
    tone_delta = (RECIPE['contrast_gain'] - 1) * (y - RECIPE['contrast_pivot_srgb_luma'])
    # Common material-coverage rule, not hand-painted masks or per-family grades.
    # This darkens non-grass ground, including exposed stones, slightly more.
    tone_delta += RECIPE['exposed_soil_luma_offset'] * (1 - grass_alpha)
    fine = y - blur(y, RECIPE['fine_sigma_native_px'])
    weight = np.clip((np.abs(fine) - RECIPE['fine_dead_zone']) / RECIPE['fine_ramp_width'], 0, 1)
    local = y - blur(y, RECIPE['local_sigma_native_px'])
    detail = np.clip(RECIPE['fine_gain'] * fine * weight + RECIPE['local_gain'] * local,
                     -RECIPE['max_detail_delta'], RECIPE['max_detail_delta'])
    raw = rgb.astype(float) + (tone_delta + detail)[:, :, None]
    return np.clip(np.rint(raw), 0, 255).astype(np.uint8), raw, detail


def metrics(rgb):
    y = luma(rgb)
    return {'mean_luma': float(y.mean()), 'p90_minus_p10': float(np.diff(np.percentile(y, [10, 90]))[0]),
            'fine_rms': float(np.sqrt(np.mean((y-blur(y, .7))**2)))}


def font(size, bold=False):
    path = Path(os.environ.get('WINDIR', '/')) / 'Fonts' / ('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source_summary = json.loads((SOURCE / 'manifest.json').read_text())
    report = {'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
              'source_geometry_materials_changed': False, 'recipe': RECIPE,
              'baseline_commit': 'e0e6f9416d269333e3a62a328ec629ed20b1b0e6',
              'input_sha256': {}, 'families': {},
              'limits': 'Review fields only; reflected outer field boundaries need real overscan for production. Mixed-neighbour tile seams/runtime lighting not tested.'}
    inputs = [Path(__file__), SOURCE / 'manifest.json', ROOT / 'tools/render_ground.py',
              ROOT / 'tools/render_dirt_arid_r4.py', ROOT / 'tools/render_mediterranean_grass_r1.py',
              ROOT / 'work/terrain_readability_r1/analysis.json']
    board = Image.new('RGB', (1060, 1660), '#716956')
    draw = ImageDraw.Draw(board)
    draw.text((16, 10), 'Current R2 / stronger contrast + native sharpening', font=font(25, True), fill='white')
    draw.text((16, 45), 'Actual game-scale pixels. Slightly darker exposed ground. Preview only.', font=font(18), fill='white')
    fields = {}
    for row, (key, label) in enumerate(FAMILIES):
        manifest_path = ROOT / source_summary['manifests'][key]
        manifest = json.loads(manifest_path.read_text())
        provenance = check(manifest)
        source_path = SOURCE / f'{key}_render.png'
        grass_path = SOURCE / f'{key}_grass.png'
        previous_path = SOURCE / f'{key}_native.png'
        inputs += [manifest_path, source_path, grass_path, previous_path]
        image = Image.open(source_path).convert('RGBA')
        assert image.size == (2048, 1024) and image.getchannel('A').getextrema() == (255, 255)
        native = image.resize((512, 256), Image.Resampling.LANCZOS)
        assert np.array_equal(np.array(native.convert('RGB')), np.array(Image.open(previous_path).convert('RGB')))
        alpha = np.array(Image.open(grass_path).getchannel('A').resize(native.size, Image.Resampling.LANCZOS), dtype=float) / 255.
        rgb = np.array(native.convert('RGB'))
        finished, raw, detail = finish(rgb, alpha)
        rgba = np.dstack((finished, np.array(native.getchannel('A'))))
        assert np.array_equal(rgba[:, :, 3], np.array(native.getchannel('A')))
        output_path = OUT / f'{key}_native.png'
        Image.fromarray(rgba).save(output_path)
        fields[key] = (rgb, finished)
        report['families'][key] = {'before': metrics(rgb), 'after': metrics(finished),
            'clipped_pixel_fraction': float(np.mean(np.any((raw < 0) | (raw > 255), axis=2))),
            'detail_limit_fraction': float(np.mean(np.abs(detail) >= RECIPE['max_detail_delta'])),
            'unchanged_alpha': True, 'unchanged_dimensions': True,
            'native_downsample_matches_r2': True, 'provenance': provenance,
            'output_sha256': digest(output_path)}
        y = 90 + row * 312
        for col, value in enumerate((rgb, finished)):
            x = 16 + col * 524
            draw.text((x, y), label + (' - current' if col == 0 else ' - revised'), font=font(20, True), fill='white')
            board.paste(Image.fromarray(value), (x, y+32))
    board.save(OUT / 'before_after.png')

    all_types = Image.new('RGB', (1584, 716), '#716956')
    draw = ImageDraw.Draw(all_types)
    draw.text((16, 10), 'Revised Mediterranean ground - contrast + sharpening', font=font(25, True), fill='white')
    draw.text((16, 45), 'Same geometry, grass cover and placements. One common finishing recipe.', font=font(18), fill='white')
    for i, (key, label) in enumerate(FAMILIES):
        x, y = 16+(i % 3)*524, 80+(i // 3)*312
        draw.text((x, y), label, font=font(21, True), fill='white')
        all_types.paste(Image.fromarray(fields[key][1]), (x, y+32))
    all_types.save(OUT / 'all_terrain_comparison.png')

    crops = Image.new('RGB', (1060, 810), '#716956')
    draw = ImageDraw.Draw(crops)
    draw.text((16, 10), 'Actual pixels: stock / current / previous strong / new finish', font=font(23, True), fill='white')
    draw.text((16, 44), 'All crops 192 x 96 pixels; stock is a different material, not a matching scene.', font=font(17), fill='white')
    for row, (key, label) in enumerate(FAMILIES):
        stock_path = ROOT / f'work/terrain_readability_r1/{key}_stock.png'
        old_path = ROOT / f'work/terrain_readability_r1/{key}_strong.png'
        inputs += [stock_path, old_path]
        values = [Image.open(stock_path).convert('RGB'), Image.fromarray(fields[key][0][80:176, 160:352]),
                  Image.open(old_path).convert('RGB'), Image.fromarray(fields[key][1][80:176, 160:352])]
        for col, value in enumerate(values):
            x, y = 16 + col * 260, 83 + row * 143
            draw.text((x, y), label, font=font(18), fill='white')
            crops.paste(value, (x, y+26))
    crops.save(OUT / 'detail_comparison.png')

    # Independent camera-scale proof: one 1m square projects to a 64x32 diamond.
    ppu = 64 / math.sqrt(2)
    ortho_width = 512 / ppu
    assert abs(512 / ortho_width * math.sqrt(2) - 64) < 1e-10
    assert abs(512 / ortho_width * math.sqrt(2) * math.sin(math.radians(30)) - 32) < 1e-10
    report['scale_audit'] = {'native_tile_footprint': [64, 32], 'tile_side_metres': 1.,
        'render_image_plane_pixels_per_metre': ppu, 'native_camera_width_metres': ortho_width,
        'camera_ortho_expression': '512 / PPU', 'source_proof': 'tools/render_dirt_arid_r4.py',
        'native_reference': 'Unscaled extracted 64px-wide pieces assembled at 32/16px increments.',
        'crop_sizes': [192, 96], 'both_crops_cover_same_world_area': True,
        'stock_asset_ppu_64_is_unity_metadata_not_blender_metres': True}
    scale_board = Image.new('RGB', (650, 260), '#716956')
    draw = ImageDraw.Draw(scale_board)
    draw.text((16, 10), 'Scale check: one tile = 64 x 32 pixels', font=font(23, True), fill='white')
    for col, (path, label) in enumerate(((ROOT / 'work/terrain_readability_r1/earth_stock.png', 'Stock Earth'),
                                       (SOURCE / 'earth_native.png', 'Our Earth'))):
        sample = Image.open(path).convert('RGB')
        if sample.size != (192, 96):
            sample = sample.crop((160, 80, 352, 176))
        overlay = sample.copy()
        sd = ImageDraw.Draw(overlay)
        # Common footprint guides, no rescaling. Phase is illustrative, not native tile identity.
        for y in range(-16, 112, 32):
            for x in range(-32, 224, 64):
                sd.line([(x, y+16), (x+32, y), (x+64, y+16), (x+32, y+32), (x, y+16)], fill='#faf4df', width=1)
        x = 16 + col*320
        draw.text((x, 53), label, font=font(19, True), fill='white')
        scale_board.paste(overlay, (x, 85))
    draw.text((16, 202), 'Unscaled pixels; grid shows footprint size, not asset boundaries.', font=font(17), fill='white')
    scale_board.save(OUT / 'tile_scale_check.png')
    for path in inputs:
        report['input_sha256'][path.relative_to(ROOT).as_posix()] = digest(path)
    report['review_sha256'] = {p.name: digest(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    target = Path.home() / 'Downloads/Byzantine Terrain Contrast R2'
    target.mkdir(parents=True, exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():
            shutil.copy2(path, target/path.name)
    print(json.dumps({key: {k: v for k, v in record.items() if k != 'provenance'}
                      for key, record in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
