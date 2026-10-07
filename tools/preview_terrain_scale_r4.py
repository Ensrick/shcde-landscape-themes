"""Preview revised 3D ground at native scale, plus retained rocks/marsh grass.

No game writes. Finishes complete fields once before cuts; original installed
0.2.7 and approved R3 fields remain unchanged. Pillow/NumPy only.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw

from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import finish, font, luma, metrics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/terrain_scale_r4'
SOURCE = ROOT / 'work/mediterranean_rocky_r3'
BASE = ROOT / 'work/terrain_soil_r3'
NATIVE = ROOT / 'work/legacy_terrain/crusader'
FAMILIES = [('earth', 'Earth 2%'), ('rocky', 'Rocky 5%'),
            ('scrub', 'Thin 25%'), ('thick_scrub', 'Thick 55%'), ('oasis', 'Oasis 80%')]
BASELINE_LABELS = {'earth': 'Earth 2%', 'rocky': 'Rocky 5%',
                   'scrub': 'Thin 30%', 'thick_scrub': 'Thick 60%', 'oasis': 'Oasis 90%'}
SOIL_RGB_OFFSET = np.array([-35., -30., -23.])
BG = '#716956'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def earth_finish(key, report):
    manifest_path = ROOT / f'work/mediterranean_rocky_r3_{key}/manifest.json'
    manifest = json.loads(manifest_path.read_text())
    provenance = check(manifest)
    source_path = SOURCE / f'{key}_render.png'
    grass_path = SOURCE / f'{key}_grass.png'
    source = Image.open(source_path).convert('RGBA')
    assert source.size == (2048, 1024)
    native = np.array(source.resize((512, 256), Image.Resampling.LANCZOS))
    alpha = np.array(Image.open(grass_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
    stones = np.zeros_like(alpha)
    inputs = [manifest_path, source_path, grass_path]
    if key != 'earth':
        stone_path = SOURCE / f'{key}_stones_visible.png'
        stones = np.array(Image.open(stone_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
        inputs.append(stone_path)
    rgb, raw, detail = finish(native[:, :, :3], alpha)
    soil = np.clip(1 - alpha - stones, 0, 1)
    requested = soil[:, :, None] * SOIL_RGB_OFFSET
    delta = np.maximum(requested, -rgb.astype(float))
    revised = np.rint(rgb.astype(float) + delta).astype(np.uint8)
    solid = soil <= .001
    assert np.array_equal(revised[solid], rgb[solid])
    made = np.dstack((revised, native[:, :, 3]))
    assert np.all(made[:, :, 3] == 255)
    path = OUT / f'{key}_native.png'
    Image.fromarray(made).save(path)
    old = load(BASE / f'{key}_native.png')
    trials = manifest['coverage_calibration'][key]
    target = {'earth': .02, 'rocky': .05, 'scrub': .25, 'thick_scrub': .55, 'oasis': .80}[key]
    actual = trials[-1]['projected_alpha_cover']
    assert abs(actual - target) <= .005, (key, target, actual)
    assert manifest['size_multiplier_from_installed'] == 1.25
    if key != 'earth':
        assert manifest['stones']['size_multiplier_from_installed'] == 1.25
    report['families'][key] = {
        'target_projected_grass_coverage': target, 'measured_coverage': actual,
        'grass_size_multiplier': 1.25, 'stones_size_multiplier': 1.25 if key != 'earth' else None,
        'old_metrics': metrics(old[:, :, :3]), 'new_metrics': metrics(revised),
        'soil_rgb_offset_after_r2_finish': SOIL_RGB_OFFSET.tolist(),
        'fully_exposed_soil_mean_rgb': revised[soil > .95].mean(axis=0).tolist(),
        'visible_stone_alpha_fraction': float(stones.mean()), 'provenance': provenance,
        'output_sha256': sha(path), 'field_root_count': manifest['families'][key]['field_root_count'],
    }
    for p in inputs + [BASE / f'{key}_native.png']:
        report['input_sha256'][p.relative_to(ROOT).as_posix()] = sha(p)
    return old, made


def comparisons(fields):
    for name, keys in [('grass_comparison', ['scrub', 'thick_scrub', 'oasis']),
                       ('earth_rocky_comparison', ['earth', 'rocky'])]:
        board = Image.new('RGB', (1060, 100 + len(keys) * 306), BG)
        d = ImageDraw.Draw(board)
        d.text((16, 10), 'Installed / proposed: same native pixel scale', font=font(25, True), fill='white')
        d.text((16, 47), 'Larger 3D detail; darker earthy soil. These fields are not installed.', font=font(18), fill='white')
        for row, key in enumerate(keys):
            label = dict(FAMILIES)[key]
            for col, pixels in enumerate(fields[key]):
                x, y = 16 + col * 524, 82 + row * 306
                old_label = BASELINE_LABELS[key]
                d.text((x, y), (old_label + ' - installed baseline') if col == 0 else (label + ' - proposed'), font=font(20, True), fill='white')
                board.paste(Image.fromarray(pixels[:, :, :3]), (x, y + 30))
        board.save(OUT / f'{name}.png')
    detail = Image.new('RGB', (1060, 820), BG)
    d = ImageDraw.Draw(detail)
    d.text((16, 10), 'Installed / proposed: identical 2x pixel enlargement', font=font(25, True), fill='white')
    d.text((16, 48), 'Same 256x96 native crop; no smoothing of the enlargement.', font=font(18), fill='white')
    for row, key in enumerate(['scrub', 'thick_scrub', 'oasis']):
        for col, pixels in enumerate(fields[key]):
            x, y = 16 + col * 524, 84 + row * 244
            d.text((x, y), BASELINE_LABELS[key] if col == 0 else dict(FAMILIES)[key], font=font(19, True), fill='white')
            crop = Image.fromarray(pixels[80:176, 128:384, :3]).resize((512, 192), Image.Resampling.NEAREST)
            detail.paste(crop, (x, y + 29))
    detail.save(OUT / 'grass_detail_2x.png')


def retained_rocks(terrain, report):
    """Tone actual installed retained sprites. Preserve alpha and cast-dark values."""
    board = Image.new('RGBA', (1060, 1210), BG)
    d = ImageDraw.Draw(board)
    d.text((16, 10), 'Retained rock sprites: installed / pale limestone proposal', font=font(24, True), fill='white')
    d.text((16, 49), 'Same native shapes and sizes, displayed at 2x. Shadows and texture retained.', font=font(17), fill='white')
    samples = [('tile_rocks8', [1, 5, 9], 250), ('tile_rocks8', [529, 537, 661], 452),
               ('tile_cliffs', [1, 3, 9], 1148)]
    rows = {}
    for line in (terrain / 'frames.tsv').read_text().splitlines():
        if line and not line.startswith('#'):
            c = line.split('\t')
            rows[(int(c[0]), int(c[1]))] = c
    report['retained_rocks'] = []
    for group, ids, baseline in samples:
        for j, sid in enumerate(ids):
            path = terrain / group / f'{sid:04}.png'
            source_reference = None
            if not path.exists():
                row = rows[(56 if group == 'tile_rocks8' else 9, sid)]
                assert row[2] == '12'
                path = NATIVE / 'tile_land3' / f'{int(row[3]):04}.png'
                source_reference = {'GM': 12, 'id': int(row[3])}
            a = load(path)
            rgb = a[:, :, :3].astype(float)
            y = luma(rgb)
            t = np.clip((y - 28) / 105, 0, 1)
            t = t * t * (3 - 2 * t)
            # Lighten mid/high stone surfaces, not the black gaps/shadow strokes.
            new_y = y + 37 * t + .08 * (y - 115) * t
            chroma = rgb - y[:, :, None]
            warm = np.array([6., 3., -3.])
            changed = np.clip(np.rint(new_y[:, :, None] + .50 * chroma + t[:, :, None] * warm), 0, 255).astype(np.uint8)
            changed[y <= 28] = a[:, :, :3][y <= 28]
            b = np.dstack((changed, a[:, :, 3]))
            assert np.array_equal(a[:, :, 3], b[:, :, 3])
            dest = OUT / 'retained_rocks' / group / f'{sid:04}.png'
            dest.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(b).save(dest)
            for col, pixels in enumerate([a, b]):
                x = 16 + col * 524 + j * 156
                image = Image.fromarray(pixels).resize((a.shape[1] * 2, a.shape[0] * 2), Image.Resampling.NEAREST)
                board.alpha_composite(image, (x, baseline - image.height))
                d.text((x, baseline + 5), str(sid), font=font(15), fill='white')
            report['retained_rocks'].append({'group': group, 'id': sid, 'source_reference': source_reference, 'alpha_preserved': True,
                'deep_shadow_rgb_preserved': True, 'input_sha256': sha(path), 'output_sha256': sha(dest),
                'mean_opaque_luma_before': float(y[a[:, :, 3] > 240].mean()),
                'mean_opaque_luma_after': float(luma(changed)[a[:, :, 3] > 240].mean())})
    board.convert('RGB').save(OUT / 'retained_rocks_comparison.png')


def marsh_grass(fields, report):
    """Only grassy native Marsh17-28; wet/reed1-16,29-152 remain unchanged."""
    inventory = json.loads((NATIVE / 'inventory.json').read_text())
    field = fields['oasis'][1]
    board = Image.new('RGBA', (1060, 520), BG)
    d = ImageDraw.Draw(board)
    d.text((16, 10), 'Marsh grass pieces: native / shared-ground proposal', font=font(24, True), fill='white')
    d.text((16, 48), 'Only IDs17-28. All wet soil and reed sprites stay native. Routing review still pending.', font=font(17), fill='white')
    report['marsh_grass'] = []
    for i, sid in enumerate(range(17, 29)):
        path = NATIVE / 'tile_land_macros' / f'{sid:04}.png'
        a = load(path)
        ref = inventory['sprites'][f'tile_land_macros/{sid}']
        assert hashlib.sha256(a.tobytes()).hexdigest() == ref['rgba_sha256']
        h, w = a.shape[:2]
        # Phase-shifted one-pixel lookup; no perspective warp or resampling.
        yy, xx = np.indices((h, w))
        pixels = field[60 + (i // 4) * 40 + yy, 120 + (i % 4) * 72 + xx, :3].copy()
        if sid <= 20:
            pixels = np.rint(pixels.astype(float) * .86).astype(np.uint8)
        b = np.dstack((pixels, a[:, :, 3]))
        dest = OUT / 'marsh_grass' / f'{sid:04}.png'
        dest.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(b).save(dest)
        for col, pixels in enumerate([a, b]):
            x = 16 + col * 524 + (i % 4) * 128
            y = 92 + (i // 4) * 132
            im = Image.fromarray(pixels).resize((w * 2, h * 2), Image.Resampling.NEAREST)
            board.alpha_composite(im, (x, y))
            d.text((x, y + h * 2 + 3), str(sid), font=font(15), fill='white')
        report['marsh_grass'].append({'id': sid, 'alpha_preserved': True,
            'input_sha256': sha(path), 'output_sha256': sha(dest), 'native_pivot': ref['pivot']})
    board.convert('RGB').save(OUT / 'marsh_grass_comparison.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--terrain', type=Path, required=True, help='Actual installed themes/byzantine/terrain directory')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    report = {'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
        'preview_native_dimensions': [512, 256], 'families': {},
        'input_sha256': {'tools/preview_terrain_scale_r4.py': sha(Path(__file__))},
        'limits': 'Finite field review only. No production cuts, mixed-neighbour tests, new marsh routing or game lighting tested.'}
    fields = {key: earth_finish(key, report) for key, _ in FAMILIES}
    comparisons(fields)
    retained_rocks(args.terrain.resolve(), report)
    marsh_grass(fields, report)
    report['review_sha256'] = {p.name: sha(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    downloads = Path.home() / 'Downloads/Byzantine Terrain Scale R4'
    downloads.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob('*.png'):
        shutil.copy2(p, downloads / p.name)
    shutil.copy2(OUT / 'manifest.json', downloads / 'manifest.json')
    print(json.dumps({k: {n: v for n, v in row.items() if n != 'provenance'} for k, row in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
