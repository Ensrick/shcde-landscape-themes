"""Read installed native terrain and compare retained blocks. Review only; no deployment.

Usage: python tools/research_legacy_terrain.py crusader|stronghold
Extracted native pixels and reports stay in ignored work/legacy_terrain.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import gc
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'ranger-sprite-prototype/.deps'))
import UnityPy

COMMON = Path(r'C:\Program Files (x86)\Steam\steamapps\common')
GAMES = {
    'crusader': COMMON/'Stronghold Crusader Definitive Edition/Stronghold Crusader Definitive Edition_Data',
    'stronghold': COMMON/'Stronghold Definitive Edition/Stronghold 1 Definitive Edition_Data',
}
GROUPS = ('tile_land_macros', 'tile_land8', 'tile_land_and_stones', 'tile_rocks8',
          'tile_chevrons', 'tile_land3', 'tile_cliffs', 'rock_chips')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', choices=GAMES)
    parser.add_argument('--all-height-frames', action='store_true')
    parser.add_argument('--scan-containers', action='store_true',
                        help='Inventory terrain-like sprite/texture names in the other local Unity containers.')
    args = parser.parse_args()
    out = ROOT/'work/legacy_terrain'/args.game
    out.mkdir(parents=True, exist_ok=True)
    source = GAMES[args.game]/'resources.assets'
    env = UnityPy.load(str(source))
    records, counts = {}, {}
    for obj in env.objects:
        if obj.type.name != 'Sprite':
            continue
        name = obj.peek_name() or ''
        match = re.match(r'^(' + '|'.join(GROUPS) + r')[ _-]+(\d+)$', name, re.I)
        if not match:
            continue
        group, sid = match.group(1).lower(), int(match.group(2))
        counts[group] = counts.get(group, 0) + 1
        sprite = obj.read()
        row = {'name':name, 'size':[sprite.m_Rect.width, sprite.m_Rect.height],
               'pivot':[sprite.m_Pivot.x, sprite.m_Pivot.y], 'ppu':sprite.m_PixelsToUnits}
        # All macro frames establish provenance even if SH1 arranges blocks differently.
        # Small samples of height families establish useful visual references.
        if args.all_height_frames or group == 'tile_land_macros' or sid in (1, 4, 17, 32, 65, 129, 257, 385, 481, 512):
            image = sprite.image.convert('RGBA')
            row['image_size'] = list(image.size)
            row['rgba_sha256'] = hashlib.sha256(image.tobytes()).hexdigest()
            row['alpha_sha256'] = hashlib.sha256(image.getchannel('A').tobytes()).hexdigest()
            target = out/group/f'{sid:04d}.png'
            target.parent.mkdir(exist_ok=True)
            image.save(target)
        records[f'{group}/{sid}'] = row
    (out/'inventory.json').write_text(json.dumps({'game':args.game, 'source':str(source),
        'counts':counts, 'sprites':records}, indent=2), encoding='utf-8')
    print(json.dumps({'game':args.game,'counts':counts,'output':str(out)}, indent=2), flush=True)
    if args.scan_containers:
        del env, obj, sprite
        gc.collect()
        containers = {}
        for path in GAMES[args.game].glob('*.assets'):
            if path == source:
                continue
            env = UnityPy.load(str(path))
            types = Counter()
            matches = []
            for obj in env.objects:
                types[obj.type.name] += 1
                if obj.type.name not in ('Sprite', 'Texture2D', 'SpriteAtlas'):
                    continue
                name = obj.peek_name() or ''
                if any(term in name.lower() for term in ('tile', 'grass', 'terrain', 'ground', 'land', 'sh1')):
                    matches.append({'type':obj.type.name,'name':name,'path_id':obj.path_id})
            containers[path.name] = {'types':dict(types), 'terrain_names':matches}
            print(path.name, 'types', dict(types), 'terrain names', len(matches), flush=True)
            del env, obj
            gc.collect()
        (out/'other_containers.json').write_text(json.dumps(containers,indent=2),encoding='utf-8')

if __name__ == '__main__':
    main()
