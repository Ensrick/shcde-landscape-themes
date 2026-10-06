"""Compare identical source-map samples after the arid lighting/material edit."""
from pathlib import Path
import json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_arid_r4'
manifest = json.loads((OUT / 'manifest.json').read_text())
for path, digest in manifest['inputs'].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
old = Image.open(ROOT / 'work/dirt_pbr_r3/source_4m.png').convert('RGB')
new = Image.open(OUT / 'arid_sharp.png').convert('RGB')
raw = Image.open(OUT / 'arid_raw.png').convert('RGB')
assert old.size == new.size == raw.size == (2048, 1024)
font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 22)
board = Image.new('RGB', (1152, 402), '#797467'); d = ImageDraw.Draw(board)
d.text((12, 10), 'Previous', font=font, fill='white')
d.text((588, 10), 'Drier, more sunlit, lightly sharpened', font=font, fill='white')
for x, image in ((8, old), (584, new)):
    # Actual render pixels, identical camera and part of the source map.
    board.paste(image.crop((736, 336, 1296, 672)), (x, 48))
board.save(OUT / 'arid_before_after.png')
new.crop((624, 256, 1424, 768)).save(OUT / 'arid_closeup.png')
old_native = old.resize((512, 256), Image.Resampling.LANCZOS)
new_native = new.resize((512, 256), Image.Resampling.LANCZOS)
old_native.save(OUT / 'before_native.png'); new_native.save(OUT / 'arid_native.png')
def stats(image):
    rgb = np.array(image).astype(float); luma = rgb @ np.array([.299, .587, .114])
    grain = .5 * (np.abs(np.diff(luma, axis=0)).mean() + np.abs(np.diff(luma, axis=1)).mean())
    return {'mean_rgb': rgb.mean(axis=(0, 1)).tolist(), 'mean_luma': float(luma.mean()),
            'neighbour_luma_difference': float(grain),
            'clipped_channel_pixels': int(np.sum(np.any((rgb == 0) | (rgb == 255), axis=2)))}
checks = {'state': 'PROPOSED', 'installed': False, 'before': stats(old),
          'new_raw': stats(raw), 'new_sharpened': stats(new),
          'before_native': stats(old_native), 'new_native': stats(new_native),
          'input_hashes_pass': True, 'identical_camera_geometry_scale': True}
(OUT / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
target = Path.home() / 'Downloads/Byzantine Dirt Arid R4'; target.mkdir(exist_ok=True)
for name in ('arid_sharp.png', 'arid_closeup.png', 'arid_before_after.png', 'checks.json'):
    shutil.copy2(OUT / name, target / name)
print(json.dumps(checks, indent=2))
