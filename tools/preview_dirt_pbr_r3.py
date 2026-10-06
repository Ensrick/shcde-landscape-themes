"""Show real Cycles close-ups separately from native-size ground proofs."""
from pathlib import Path
import hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_pbr_r3'
manifest = json.loads((OUT / 'manifest.json').read_text())
for path, expected in manifest['inputs'].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 22)
small = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 17)
cases = [('source_2m', 'Untouched PBR - 2 m'), ('source_4m', 'Untouched PBR - 4 m'),
         ('source_6m', 'Untouched PBR - 6 m'), ('original_blend_4m', 'Earlier two-sample method - 4 m')]
board = Image.new('RGB', (1152, 764), '#797467')
draw = ImageDraw.Draw(board)
draw.text((12, 10), 'Source PBR recovery - genuine render close-ups', font=font, fill='white')
checks = []
for index, (name, label) in enumerate(cases):
    raw = Image.open(OUT / f'{name}.png').convert('RGBA')
    x, y = (index % 2) * 576, 53 + (index // 2) * 340
    draw.text((x + 12, y), label, font=small, fill='white')
    # Actual raw Cycles pixels, no resize or repainting.
    close = raw.crop((736, 352, 1296, 648))
    assert close.getchannel('A').getextrema() == (255, 255)
    close.convert('RGB').save(OUT / f'{name}_closeup.png')
    board.paste(close, (x + 8, y + 31))
    native = raw.resize((512, 256), Image.Resampling.LANCZOS).convert('RGB')
    native.save(OUT / f'{name}_native.png')
    checks.append({'name': name, 'native_luma_stddev': float(np.std(np.array(native) @ np.array([.299, .587, .114]))),
                   'closeup': 'actual Cycles pixels; not nearest-neighbour enlargement'})
draw.text((12, 730), 'Material review only - no native sprite export or installation. Flat geometry; no grass.', font=small, fill='white')
board.save(OUT / 'source_pbr_comparison.png')
native_board = Image.new('RGB', (1024, 587), '#797467'); d = ImageDraw.Draw(native_board)
for index, (name, label) in enumerate(cases):
    x, y = (index % 2) * 512, (index // 2) * 290
    d.text((x + 10, y + 4), label + ' - native scale', font=small, fill='white')
    native_board.paste(Image.open(OUT / f'{name}_native.png'), (x, y + 28))
native_board.save(OUT / 'native_pbr_comparison.png')
(OUT / 'checks.json').write_text(json.dumps({'state': 'PROPOSED', 'installed': False, 'checks': checks}, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Dirt PBR Recovery R3'; target.mkdir(exist_ok=True)
for path in OUT.glob('*comparison.png'): shutil.copy2(path, target / path.name)
for path in OUT.glob('*closeup.png'): shutil.copy2(path, target / path.name)
print('Source PBR close-ups and native-size proofs prepared; no installation')
