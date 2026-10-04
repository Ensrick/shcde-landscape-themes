"""Finish R7 and compare against R6 at identical native and render scales."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'tools/finish_grass_short_r5.py'
code = source.read_text(encoding='utf-8').replace('custom_grass_short_r5', 'custom_grass_sparse_r7')
code = code.replace('Byzantine Short Dry Grass R5', 'Byzantine Sparse Dry Grass R7')
exec(compile(code, str(source), 'exec'), {'__file__': str(source), '__name__': 'sparse_grass_finisher'})
OUT = ROOT / 'work/custom_grass_sparse_r7'
checks = json.loads((OUT / 'checks.json').read_text())
old = json.loads((ROOT / 'work/custom_grass_scatter_r6/checks.json').read_text())
fractions = np.array([r['grass_coverage_fraction'] for r in checks['checks']])
checks['density_coefficient_of_variation'] = float(fractions.std() / fractions.mean())
checks['baseline_r6_coverage_mean'] = old['coverage_mean']
assert checks['coverage_mean'] < old['coverage_mean'] * .80, 'Coverage reduction is too small'
assert checks['density_coefficient_of_variation'] < .10, 'Density varies too much'
assert checks['coverage_max'] / checks['coverage_min'] < 1.35, 'Extreme densities differ too much'
(OUT / 'checks.json').write_text(json.dumps(checks, indent=2), encoding='utf-8')
specs = json.loads((ROOT / 'tools/tile_land_macros_specs.json').read_text())
font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 20)
small = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
board = Image.new('RGBA', (1120, 860), '#373737'); d = ImageDraw.Draw(board)
d.text((16, 10), 'Short dry grass — fewer clumps, wider irregular gaps', font=font, fill='white')
order = lambda n: sorted(((r,c) for r in range(n) for c in range(n)), key=lambda p:(sum(p),p[0]))
for col, folder in enumerate(('custom_grass_scatter_r6', 'custom_grass_sparse_r7')):
    path = ROOT / 'work' / folder
    label = 'Previous R6 — 16 clumps per tile' if col == 0 else 'Proposed R7 — 10 clumps per tile'
    d.text((col*560+16,44), label, font=small, fill='white')
    field = Image.new('RGBA', (544,340), '#373737')
    for r,c in order(8):
        sid = 393+((r//4)*2+c//4)*16+order(4).index((r%4,c%4)); sp=specs[str(sid)]
        tile = Image.open(path/'tile_land_macros'/f'{sid}.png').convert('RGBA')
        ax=272+(c-r)*32; ay=50+(r+c)*16
        field.alpha_composite(tile,(round(ax-64*sp['pivotX']),round(ay-sp['h']*(1-sp['pivotY']))))
    board.alpha_composite(field,(col*560+8,68))
    d.text((col*560+16,419),'Same frames, same 4× render scale',font=small,fill='white')
    for k,sid in enumerate((305,309,325,333)):
        im=Image.open(path/'renders'/f'{sid}.png').convert('RGBA')
        px=col*560+40+(k%2)*260; py=465+(k//2)*150
        board.alpha_composite(im,(px,py+135-im.height))
        d.text((px,py+140),str(sid),font=small,fill='white')
d.text((16,831),'PROPOSED — dry brown colour and short height retained; flat ground; not installed.',font=small,fill='white')
board.convert('RGB').save(OUT/'sparse_grass_comparison.png')
dest=Path.home()/'Downloads/Byzantine Sparse Dry Grass R7'; dest.mkdir(exist_ok=True)
for name in ('sparse_grass_comparison.png','checks.json'):
    shutil.copy2(OUT/name,dest/name)
print('SPARSE_GRASS_CHECKS '+json.dumps({k:checks[k] for k in ('coverage_min','coverage_mean','coverage_max','density_coefficient_of_variation','baseline_r6_coverage_mean')}))
