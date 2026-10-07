"""Review AI source texture changes through the unchanged R6 native finish."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw

from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import font, luma, metrics
from preview_terrain_shadow_r6 import grade, RECIPE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/terrain_texture_r8/review'
SOURCE = ROOT / 'work/terrain_texture_r8/standard_src'
BASE = ROOT / 'work/terrain_texture_r7/review'
KEYS = ['earth', 'rocky', 'scrub', 'thick_scrub', 'oasis']
LABELS = {'earth': 'Earth 2%', 'rocky': 'Rocky 10%', 'scrub': 'Thin 25%',
          'thick_scrub': 'Thick 55%', 'oasis': 'Oasis 80%'}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', choices=KEYS + ['all'], default='all')
    args = parser.parse_args()
    keys = KEYS if args.family == 'all' else [args.family]
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = json.loads((BASE / 'manifest.json').read_text(encoding='utf-8'))
    report = {'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
              'source_texture_generation': 'built-in image_gen, exact prompts in assets_src/terrain_texture_r8/prompts.json',
              'baseline_commit': '8748192', 'unchanged_finish': RECIPE,
              'source_material_changes_and_thin_thick_stone_additions': True, 'families': {},
              'input_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in
                  [Path(__file__), ROOT / 'tools/preview_terrain_shadow_r6.py',
                   ROOT / 'tools/finish_mediterranean_terrain_r2.py', ROOT / 'tools/check_asset_provenance.py',
                   BASE / 'manifest.json']},
              'limits': 'Finite source material review; no native cuts, height/edge export, mixed joins or installation. Generated albedo is not a measured PBR material.'}
    fields = {}
    for key in keys:
        base_path = BASE / f'{key}_native.png'
        assert sha(base_path) == baseline['families'][key]['output_sha256']
        manifest_path = ROOT / f'work/terrain_texture_r8/standard_src_{key}/manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        gate = check(manifest)
        base_manifest_path = ROOT / f'work/terrain_texture_r7/standard_src_{key}/manifest.json'
        original = json.loads(base_manifest_path.read_text(encoding='utf-8'))
        assert manifest['placements'] == original['placements'], 'Grass transforms changed'
        original_stones = original['stones']['placements']
        assert manifest['stones']['placements'][:len(original_stones)] == original_stones, 'Existing stone transforms changed'
        if key in ('scrub', 'thick_scrub'):
            assert manifest['stones']['r8_additions']['original_prefix_count'] == 192
            assert manifest['stones']['rendered_root_count'] == (448 if key == 'scrub' else 640)
        else:
            assert manifest['stones']['placements'] == original_stones
        if key in ('earth', 'rocky'):
            assert manifest['stones']['selected_indices'] == original['stones']['selected_indices']
        assert manifest['lighting'] == original['lighting']
        source_path = SOURCE / f'{key}_render.png'
        image = Image.open(source_path).convert('RGBA')
        assert image.size == (2048, 1024) and image.getchannel('A').getextrema() == (255, 255)
        rgba = np.array(image.resize((512, 256), Image.Resampling.LANCZOS))
        grass_path = SOURCE / f'{key}_grass.png'
        grass = np.array(Image.open(grass_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
        stone_path = SOURCE / f'{key}_stones_visible.png'
        stone = np.array(Image.open(stone_path).getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
        old_source = ROOT / 'work/terrain_texture_r7/standard_src'
        alpha_checks = {}
        for name, alpha in [('grass', grass), ('stones_visible', stone)]:
            old = np.array(Image.open(old_source / f'{key}_{name}.png').getchannel('A').resize((512, 256), Image.Resampling.LANCZOS)) / 255.
            delta = np.rint(np.abs(old - alpha) * 255).astype(int)
            # Material shading can change sample/rounding outcomes at a tiny
            # number of contour pixels. Geometry must still match exactly;
            # alpha may differ only within one 8-bit level at <=3 pixels.
            if name == 'grass' or key not in ('scrub', 'thick_scrub'):
                assert delta.max() <= 1 and np.count_nonzero(delta) <= 3, (key, name, 'Coverage alpha exceeds native quantization')
            else:
                assert alpha.mean() > old.mean(), 'Added stones did not increase visible projected coverage'
            alpha_checks[name] = {'bit_exact': bool(np.array_equal(old, alpha)),
                                 'max_delta_8bit_levels': int(delta.max()),
                                 'changed_native_pixels': int(np.count_nonzero(delta))}
        revised = grade(rgba[:, :, :3], grass, stone)
        rgba[:, :, :3] = revised
        output = OUT / f'{key}_native.png'
        Image.fromarray(rgba).save(output)
        previous = np.array(Image.open(base_path).convert('RGB'))
        fields[key] = (previous, revised)
        soil = np.clip(1 - grass - stone, 0, 1)
        report['families'][key] = {'provenance': gate, 'output_sha256': sha(output),
            'unchanged_grass_and_existing_stone_transforms': True, 'added_stones': manifest['stones'].get('r8_additions'),
            'visible_stone_cover': float(stone.mean()), 'previous_visible_stone_cover': float(old.mean()) if name == 'stones_visible' else None,
            'whole_field_mean_abs_rgb_change': float(np.abs(revised.astype(float)-previous).mean()),
            'whole_field_p90_abs_rgb_change': float(np.percentile(np.abs(revised.astype(float)-previous), 90)),
            'coverage_alpha_checks': alpha_checks,
            'unchanged_lighting': True, 'geometry_dimensions': [512, 256],
            'measured_grass_coverage': manifest['coverage_calibration'][key][-1]['projected_alpha_cover'],
            'material_recipe': manifest['r8_texture_material'], 'before_metrics': metrics(previous),
            'after_metrics': metrics(revised),
            'exposed_soil_rgb_before': previous[soil > .95].mean(axis=0).tolist(),
            'exposed_soil_rgb_after': revised[soil > .95].mean(axis=0).tolist(),
            'dark_pixels_before': float((luma(previous) < 55).mean()),
            'dark_pixels_after': float((luma(revised) < 55).mean())}
        for p in [manifest_path, base_manifest_path, base_path, source_path, grass_path, stone_path]:
            report['input_sha256'][p.relative_to(ROOT).as_posix()] = sha(p)
    for name, chosen in [('earth_rocky_comparison', [k for k in ('earth', 'rocky') if k in keys]),
                         ('grass_comparison', [k for k in ('scrub', 'thick_scrub', 'oasis') if k in keys])]:
        if not chosen:
            continue
        board = Image.new('RGB', (1064, 90 + len(chosen) * 306), '#716956')
        d = ImageDraw.Draw(board)
        d.text((16, 8), 'Previous R7 / Stronger Greek countryside textures', font=font(24, True), fill='white')
        d.text((16, 45), 'Same native scale, grass and sunlight; added Thin/Thick stones. Preview only.', font=font(17), fill='white')
        for row, key in enumerate(chosen):
            for col, pixels in enumerate(fields[key]):
                x, y = 16 + col * 524, 83 + row * 306
                d.text((x, y), LABELS[key] + (' - previous R7' if col == 0 else ' - proposed R8'), font=font(19, True), fill='white')
                board.paste(Image.fromarray(pixels), (x, y + 29))
        board.save(OUT / f'{name}.png')
    report['review_sha256'] = {p.name: sha(p) for p in OUT.glob('*.png')}
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8', newline='\n')
    download = Path.home() / 'Downloads/Byzantine Terrain Texture R8'
    download.mkdir(parents=True, exist_ok=True)
    for p in OUT.iterdir():
        if p.is_file():
            shutil.copy2(p, download / p.name)
    for name in ['soil_ai_raw.png', 'limestone_ai_raw.png', 'prompts.json']:
        shutil.copy2(ROOT / 'assets_src/terrain_texture_r8' / name, download / name)
    print(json.dumps({k: {n: v for n, v in d.items() if n not in ('provenance', 'material_recipe')} for k, d in report['families'].items()}, indent=2))


if __name__ == '__main__':
    main()
