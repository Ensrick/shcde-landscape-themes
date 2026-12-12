"""Local-only native tree reference: frame rectangles, pivots and labelled sheets.

Requires UnityPy and Pillow. No game files are modified. Output is git-ignored.
Usage: python extract_native_trees.py GAME_RESOURCES_ASSETS OUTPUT_DIR
Optional UNITYPY_DEPS environment variable selects an existing compatible dependency tree.
"""
import json
import os
import re
import sys
from pathlib import Path
if os.environ.get('UNITYPY_DEPS'):
    sys.path.insert(0, os.environ['UNITYPY_DEPS'])
import UnityPy
from PIL import Image, ImageDraw

asset, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
env = UnityPy.load(str(asset))
groups = {}
for obj in env.objects:
    if obj.type.name != 'Sprite':
        continue
    name = obj.peek_name()
    match = re.fullmatch(r'(tree_pine|tree_birch|Tree_Oak|Tree_Chestnut)-(\d+)', name or '')
    if match:
        groups.setdefault(match[1], []).append((int(match[2]), obj))
records = {}
for group, entries in groups.items():
    entries.sort(key=lambda pair: pair[0])
    # 21 per row is exploratory, NOT an assertion about native animation layout.
    cols, cell_w, cell_h = 21, 170, 180
    sheet = Image.new('RGB', (cols*cell_w, ((len(entries)+cols-1)//cols)*cell_h), '#5e5a51')
    draw = ImageDraw.Draw(sheet)
    rows = []
    for i, (index, obj) in enumerate(entries):
        sprite = obj.read()
        frame = sprite.image.convert('RGBA')
        rect, pivot = sprite.m_Rect, sprite.m_Pivot
        rows.append(dict(name=obj.peek_name(), frame=index, size=list(frame.size),
                         rect=dict(x=rect.x, y=rect.y, width=rect.width, height=rect.height),
                         pivot=dict(x=pivot.x, y=pivot.y), ppu=sprite.m_PixelsToUnits))
        display = frame.copy()
        display.thumbnail((cell_w-8, cell_h-24))
        x, y = (i%cols)*cell_w, (i//cols)*cell_h
        sheet.paste(display, (x+(cell_w-display.width)//2,y+cell_h-5-display.height), display)
        draw.text((x+5,y+3), str(index), fill='white')
    sheet.save(out / (group + '_contact.png'))
    records[group] = rows
(out / 'frames.json').write_text(json.dumps(records, indent=2),encoding='utf-8')
print(json.dumps({name: len(rows) for name, rows in records.items()}))
