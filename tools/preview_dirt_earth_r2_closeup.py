"""Enlarge the native dirt review without changing any asset or its colours."""
from pathlib import Path
import shutil
from PIL import Image

root = Path(__file__).resolve().parents[1]
out = root / 'work/dirt_earth_r2'
image = Image.open(out / 'mixed_native.png').convert('RGBA')
# Entirely inside the field: no background or labels consuming preview space.
crop = image.crop((384, 184, 640, 328))
assert crop.getchannel('A').getextrema() == (255, 255)
crop.resize((1024, 576), Image.Resampling.NEAREST).save(out / 'soil_native_closeup_4x.png')
target = Path.home() / 'Downloads/Byzantine Bare Dirt Earth R2'
target.mkdir(exist_ok=True)
shutil.copy2(out / 'soil_native_closeup_4x.png', target / 'soil_native_closeup_4x.png')
print('4x nearest-neighbour enlargement; native RGB unchanged; not installed')
