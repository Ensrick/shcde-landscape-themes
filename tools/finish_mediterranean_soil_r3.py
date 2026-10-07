"""Darken shared soil only; retain R2 native contrast/sharpening and cover."""
from pathlib import Path
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw
from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import ROOT, SOURCE, FAMILIES, digest, font, metrics

BASE = ROOT / 'work/terrain_finish_r2'
OUT = ROOT / 'work/terrain_soil_r3'
SOIL_OFFSET = -14.


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = json.loads((BASE / 'manifest.json').read_text())
    source = json.loads((SOURCE / 'manifest.json').read_text())
    inputs = [Path(__file__), ROOT / 'tools/finish_mediterranean_terrain_r2.py',
              BASE / 'manifest.json', SOURCE / 'manifest.json']
    report = {'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
        'baseline_commit': 'e4e69af5fd1a1f9918c93ee075ac97f9a4fcb397',
        'recipe': {'soil_luminance_offset_srgb': SOIL_OFFSET,
            'coverage': 'clip(1 - rendered grass alpha - rendered visible stone alpha, 0, 1)',
            'order': 'after unchanged R2 finish; round one common RGB delta and limit by minimum channel to prevent colour clipping',
            'grass_stone_boundary': 'antialiased mixed soil pixels darken proportionally'},
        'input_sha256': {}, 'families': {},
        'limits': 'Finite review fields only; native tile cuts/neighbours/transitions/runtime not tested. Coverage is a rendered alpha approximation, not material-ID soil AOV.'}
    compare = Image.new('RGB', (1060, 1660), '#716956')
    draw = ImageDraw.Draw(compare)
    draw.text((16, 10), 'Previous finish / darker shared dirt', font=font(25, True), fill='white')
    draw.text((16, 45), 'Grass, stones and sharpening retained. Soil reduced by 14 image values.', font=font(18), fill='white')
    all_types = Image.new('RGB', (1584, 716), '#716956')
    ad = ImageDraw.Draw(all_types)
    ad.text((16, 10), 'Revised soil under all five ground types', font=font(25, True), fill='white')
    ad.text((16, 45), 'Darker exposed dirt; vegetation and stone details retained. Preview only.', font=font(18), fill='white')
    detail = Image.new('RGB', (620, 810), '#716956')
    dd = ImageDraw.Draw(detail)
    dd.text((16, 10), 'Previous / darker soil - actual pixels', font=font(24, True), fill='white')
    for i, (key, label) in enumerate(FAMILIES):
        manifest_path = ROOT / source['manifests'][key]
        provenance = check(json.loads(manifest_path.read_text()))
        path = BASE / f'{key}_native.png'
        assert digest(path) == base['families'][key]['output_sha256'], key
        im = Image.open(path).convert('RGBA')
        assert im.size == (512, 256)
        rgb = np.array(im)[:, :, :3]
        grass_path = SOURCE / f'{key}_grass.png'
        grass = np.array(Image.open(grass_path).getchannel('A').resize(im.size, Image.Resampling.LANCZOS), dtype=float) / 255.
        stones = np.zeros_like(grass)
        inputs += [manifest_path, path, grass_path]
        if key != 'earth':
            stone_path = SOURCE / f'{key}_stones_visible.png'
            stones = np.array(Image.open(stone_path).getchannel('A').resize(im.size, Image.Resampling.LANCZOS), dtype=float) / 255.
            inputs.append(stone_path)
        soil = np.clip(1 - grass - stones, 0, 1)
        requested = SOIL_OFFSET * soil
        # Bound before rounding so already-dark blue/red channels cannot clip
        # independently and change the approved green/soil hue relationships.
        offset = np.rint(np.maximum(requested, -rgb.min(axis=2).astype(float))).astype(int)
        revised = (rgb.astype(int) + offset[:, :, None]).astype(np.uint8)
        rgba = np.dstack((revised, np.array(im.getchannel('A'))))
        assert np.array_equal(rgba[:, :, 3], np.array(im.getchannel('A')))
        solid_cover = soil <= .001
        assert np.array_equal(rgb[solid_cover], revised[solid_cover]), key
        delta = revised.astype(int) - rgb.astype(int)
        assert delta.max() <= 0 and delta.min() >= -14
        assert np.all((delta[:, :, 0] == delta[:, :, 1]) & (delta[:, :, 1] == delta[:, :, 2]))
        out = OUT / f'{key}_native.png'
        Image.fromarray(rgba).save(out)
        Image.fromarray(np.rint(soil * 255).astype(np.uint8)).save(OUT / f'{key}_soil_coverage.png')
        exposed = soil >= .95
        before, after = metrics(rgb), metrics(revised)
        report['families'][key] = {'before': before, 'after': after,
            'mean_soil_coverage': float(soil.mean()),
            'fully_exposed_ground_pixel_fraction': float(exposed.mean()),
            'solid_vegetation_stone_pixels_unchanged': int(solid_cover.sum()),
            'fully_exposed_ground_mean_luma_before': float((rgb @ np.array([.2126, .7152, .0722]))[exposed].mean()) if exposed.any() else None,
            'fully_exposed_ground_mean_luma_after': float((revised @ np.array([.2126, .7152, .0722]))[exposed].mean()) if exposed.any() else None,
            'output_sha256': digest(out), 'unchanged_alpha': True,
            'delta_range': [int(delta.min()), int(delta.max())], 'provenance': provenance}
        report['families'][key]['gamut_limit_fraction'] = float(np.mean(requested < -rgb.min(axis=2).astype(float)))
        y = 90 + i * 312
        for col, pixels in enumerate((rgb, revised)):
            x = 16 + col * 524
            draw.text((x, y), label + (' - previous' if col == 0 else ' - darker dirt'), font=font(20, True), fill='white')
            compare.paste(Image.fromarray(pixels), (x, y+32))
            x2, y2 = 16 + col*310, 64 + i*143
            dd.text((x2, y2), label + (' - previous' if col == 0 else ' - darker dirt'), font=font(18, True), fill='white')
            detail.paste(Image.fromarray(pixels[80:176, 160:352]), (x2, y2+25))
        x, y = 16+(i % 3)*524, 80+(i // 3)*312
        ad.text((x, y), label, font=font(21, True), fill='white')
        all_types.paste(Image.fromarray(revised), (x, y+32))
    compare.save(OUT / 'before_after.png')
    all_types.save(OUT / 'all_terrain_comparison.png')
    detail.save(OUT / 'detail_comparison.png')
    report['input_sha256'] = {p.relative_to(ROOT).as_posix(): digest(p) for p in inputs}
    report['review_sha256'] = {p.name: digest(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    target = Path.home() / 'Downloads/Byzantine Terrain Soil R3'
    target.mkdir(parents=True, exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():
            shutil.copy2(path, target / path.name)
    print(json.dumps({key: {k: v for k, v in value.items() if k != 'provenance'} for key, value in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
