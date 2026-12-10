"""Extract native olive references and apply a reproducible RGB LUT for review only.
No game files, shared textures, runtime foliage palettes or masks are modified.
"""
from pathlib import Path
import sys, json, hashlib
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[2] / 'ranger-sprite-prototype/.deps'))
import UnityPy
from PIL import Image
OUT = ROOT/'review/foliage_r4'; OUT.mkdir(parents=True, exist_ok=True)
ASSET = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Stronghold Crusader Definitive Edition\Stronghold Crusader Definitive Edition_Data\resources.assets')
env = UnityPy.load(str(ASSET))
gains = (.78, .82, .80)
lut = [round(i*g) for g in gains for i in range(256)]
records = {}
for obj in env.objects:
    if obj.type.name != 'Sprite': continue
    name = obj.peek_name()
    if name not in ('Tree_Chestnut-12', 'Tree_Chestnut-62', 'Tree_Chestnut-112'): continue
    sprite = obj.read(); current = sprite.image.convert('RGBA')
    proposed = current.convert('RGB').point(lut).convert('RGBA'); proposed.putalpha(current.getchannel('A'))
    assert proposed.getchannel('A').tobytes() == current.getchannel('A').tobytes()
    current.save(OUT/f'{name}_current.png'); proposed.save(OUT/f'{name}_proposed.png')
    records[name] = {'size':current.size, 'pivot':[sprite.m_Pivot.x,sprite.m_Pivot.y], 'ppu':sprite.m_PixelsToUnits,
                     'source_pixels_sha256':hashlib.sha256(current.tobytes()).hexdigest()}
assert len(records) == 3, records
(OUT/'olive_recipe.json').write_text(json.dumps({'preview_only':True, 'gm':31, 'rgb_gains_srgb':gains,
    'alpha_unchanged':True, 'source':str(ASSET), 'frames':records,
    'note':'Native texture reference; in-game per-tree foliage tint variants are not simulated here. No global palette changes.'},indent=2))
print('OLIVE_LUT_PREVIEW_READY', flush=True)
