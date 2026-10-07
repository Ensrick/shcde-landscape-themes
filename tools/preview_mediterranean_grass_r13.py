"""Review common sunlight and original stones; protect approved grass layout."""
from pathlib import Path
import hashlib, json, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/mediterranean_grass_r13'
manifest = json.loads((OUT / 'manifest.json').read_text())
checks = {'state': 'PROPOSED', 'installed': False, 'families': {},
          'provenance': check(manifest)}
font_dir = Path(os.environ.get('WINDIR', '/')) / 'Fonts'
def font(name, size):
    path = font_dir / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)
title, text = font('segoeuib.ttf', 25), font('segoeui.ttf', 19)
board = Image.new('RGB', (1584, 760), '#716956')
draw = ImageDraw.Draw(board)
draw.text((16, 10), 'Common brighter sunlight + original limestone stones', font=title, fill='white')
draw.text((16, 48), 'Approved grass layout retained. Native-scale fields above; source-render detail below. Preview only.', font=text, fill='white')
comparison = Image.new('RGB', (1064, 1316), '#716956')
cd = ImageDraw.Draw(comparison)
cd.text((16, 10), 'R11 - previous lighting', font=title, fill='white')
cd.text((540, 10), 'R13 - brighter sun + stones', font=title, fill='white')
limits = {'earth': (0, .02), 'scrub': (.29, .31), 'thick_scrub': (.59, .61), 'oasis': (.89, .91)}
for row, (key, item) in enumerate(manifest['families'].items()):
    field = json.loads((ROOT / item['placements_reference']).read_text())
    checks['provenance_' + key] = check(field)
    baseline_dir = ROOT / 'work' / ('mediterranean_grass_r8' if key in ('earth', 'oasis') else 'mediterranean_grass_r11')
    baseline = json.loads((baseline_dir / 'manifest.json').read_text())
    n = item['field_root_count']
    assert field['placements'][:n] == baseline['placements'][:n], key
    assert field['grass_material'] == baseline['grass_material']
    assert field['camera'] == baseline['camera']
    assert field['lighting'] == manifest['lighting']
    raw = Image.open(OUT / f'{key}_render.png').convert('RGB')
    native = raw.resize((512, 256), Image.Resampling.LANCZOS)
    native.save(OUT / f'{key}_native.png')
    detail = raw.crop((768, 384, 1280, 688))
    detail.save(OUT / f'{key}_detail.png')
    alpha = np.array(Image.open(OUT / f'{key}_grass.png').getchannel('A')).astype(int)
    old_alpha = np.array(Image.open(baseline_dir / f'{key}_grass.png').getchannel('A')).astype(int)
    assert np.abs(alpha - old_alpha).max() <= 1
    cover = float(alpha.mean() / 255.)
    assert limits[key][0] <= cover <= limits[key][1], key
    previous = Image.open(ROOT / f'work/mediterranean_grass_r11/{key}_native.png').convert('RGB')
    luma = lambda im: float((np.asarray(im, dtype=float) @ np.array([.2126, .7152, .0722])).mean())
    checks['families'][key] = {'coverage': cover, 'frozen_layout_pass': True,
        'mean_native_luma_before': luma(previous), 'mean_native_luma_after': luma(native),
        'near_white_fraction': float((np.asarray(native).min(axis=2) >= 250).mean())}
    name = {'earth':'Almost bare Earth', 'scrub':'Thin Scrub', 'thick_scrub':'Thick Scrub', 'oasis':'Oasis'}[key]
    y = 88 + 302 * row
    cd.text((16, y - 30), name, font=text, fill='white')
    comparison.paste(previous, (16, y))
    comparison.paste(native, (540, y))
    if key != 'earth':
        x = 16 + 524 * ('scrub', 'thick_scrub', 'oasis').index(key)
        draw.text((x, 86), f'{name}: {cover:.0%} grass', font=text, fill='white')
        board.paste(native, (x, 118))
        draw.text((x, 388), 'Actual source-render pixels', font=text, fill='white')
        board.paste(detail, (x, 422))
controls = [np.array(Image.open(ROOT / f'work/mediterranean_grass_r13_{f}/soil_control.png')).astype(int) for f in ('clustered','uniform')]
delta = np.abs(controls[0] - controls[1])
assert delta.max() <= 1 and delta.mean() < .1
checks['shared_soil_lighting'] = {'max_delta': int(delta.max()), 'mean_delta': float(delta.mean())}
stones = manifest['stones']
assert stones['third_party_source'] is None
assert stones['field_root_count'] == 64 and stones['shape_variants'] == 5
checks['stones'] = {'original_geometry': True, 'count': 64,
                    'isolated_alpha_cover': float(np.array(Image.open(OUT / 'stones_layer.png').getchannel('A')).mean() / 255.)}
board.save(OUT / 'three_grass_densities.png')
comparison.save(OUT / 'sunlight_stones_comparison.png')
checks['output_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted(OUT.glob('*.png')) if p.name != 'agent_probe.png'}
(OUT / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Mediterranean Grass R13'
target.mkdir(parents=True, exist_ok=True)
for file in OUT.iterdir():
    if file.suffix in ('.png', '.json', '.md'):
        shutil.copy2(file, target / file.name)
print(json.dumps({k:v for k,v in checks.items() if k in ('families','shared_soil_lighting','stones')}, indent=2))
