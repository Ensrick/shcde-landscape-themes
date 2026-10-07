"""Label unmodified native ground art; local reference only, no mod assets/install."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import struct

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'work/legacy_terrain/crusader'
OUT = ROOT / 'work/native_ground_reference_r1'
INVENTORY = json.loads((SOURCE / 'inventory.json').read_text())
COLORS = '#716956'
ENTRIES = [('earth', '1. Earth', 305, 'Cracked bare earth'),
           ('earth_stones', '2. Earth and Stones', 153, 'Earth with scattered pale stones'),
           ('scrub', '3. Scrub / Thin Scrub', 761, 'Sparse green tufts on exposed earth'),
           ('thick_scrub', '4. Thick Scrub', 1193, 'More grass between exposed soil'),
           ('oasis', '5. Oasis Grass', 457, 'Dense green ground cover'),
           ('driven_sand', '6. Driven Sand', 609, 'Coarse granular sandy ground'),
           ('beach', '7. Beach', 913, 'Fine sand and small pebbles'),
           ('marsh', '8. Marsh', 1, 'Wet ground and reed-like vegetation'),
           ('pitch', '9. Oil / Pitch', 1065, 'Dark oily ground with animated bubbles')]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size, bold=False):
    p = Path(os.environ.get('WINDIR', '/')) / 'Fonts' / ('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default(size=size)


def order(n):
    return sorted(((r, c) for r in range(n) for c in range(n)), key=lambda rc: (sum(rc), rc[0]))


def verify_table():
    # Verify the native orientation table rather than guessing cut-piece order.
    dll = Path(INVENTORY['source']).parent / 'Plugins/x86_64/CrusaderDE.dll'
    data = dll.read_bytes()
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    count = struct.unpack_from('<H', data, pe+6)[0]
    header = pe+24+struct.unpack_from('<H', data, pe+20)[0]
    rva = 0x2d4b00
    for i in range(count):
        vs, va, size, offset = struct.unpack_from('<4I', data, header+40*i+8)
        if va <= rva < va+vs:
            values = list(struct.unpack_from('<64I', data, offset+rva-va))
            expected = [order(4).index((r, c)) for r in range(4) for c in range(4)]
            assert values[32:48] == expected, 'Native macro table changed; do not guess the layout'
            return {'dll_sha256': sha(dll), 'rva': hex(rva), 'orientation': 2, 'indices': expected}
    raise ValueError('Native macro table not found')


def load(group, sid, report):
    path = SOURCE / group / f'{sid:04}.png'
    image = Image.open(path).convert('RGBA')
    ref = INVENTORY['sprites'][f'{group}/{sid}']
    assert image.size == tuple(ref['image_size'])
    assert hashlib.sha256(image.tobytes()).hexdigest() == ref['rgba_sha256'], (group, sid)
    report['input_sha256'][path.relative_to(ROOT).as_posix()] = sha(path)
    return image, ref


def field(key, base, report):
    canvas = Image.new('RGBA', (544, 320), (0, 0, 0, 0))
    pieces = []
    if key == 'pitch':
        # Pitch's16 successive frames are animation, not a4x4 cut macro!
        # Repeat eight spatial variants at animation frame0 with real anchors.
        for r in range(8):
            for c in range(8):
                pieces.append((r, c, base+16*((r*3+c*5) % 8)))
    else:
        for pattern, (r0, c0) in enumerate(((0, 0), (0, 4), (4, 0), (4, 4))):
            for index, (r, c) in enumerate(order(4)):
                pieces.append((r0+r, c0+c, base+88+pattern*16+index))
    for r, c, sid in sorted(pieces, key=lambda p: (p[0]+p[1], p[0])):
        image, ref = load('tile_land_macros', sid, report)
        assert image.width == 64 and ref['ppu'] == 64
        x = round(272+(c-r)*32-image.width*ref['pivot'][0])
        y = round(42+(r+c)*16-image.height*(1-ref['pivot'][1]))
        canvas.alpha_composite(image, (x, y))
    crop = canvas.crop((176, 96, 368, 192))
    # Native compressed-atlas extraction has slight alpha residuals even inside
    # covered soil (Marsh reaches247); reject holes rather than requiring255.
    alpha_min = crop.getchannel('A').getextrema()[0]
    assert alpha_min >= 240, (key, crop.getchannel('A').getextrema())
    report.setdefault('sample_min_alpha', {})[key] = alpha_min
    backing = Image.new('RGBA', crop.size, '#716956')
    backing.alpha_composite(crop)
    return backing.convert('RGB')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {'state': 'PROPOSED', 'reference_only': True, 'installed': False,
        'source_colors_unchanged': True, 'game_launch': False,
        'scale': '2x nearest-neighbour enlargement throughout; no filtering, sharpening or recolour',
        'limits': 'Extracted stock artwork, not screenshots or current Byzantine installation. Runtime tile shading not simulated. Representative samples, not every variant.',
        'input_sha256': {'tools/preview_native_ground_reference_r1.py': sha(Path(__file__)),
                         'work/legacy_terrain/crusader/inventory.json': sha(SOURCE/'inventory.json')},
        'native_macro_table': verify_table(), 'families': {}}
    board = Image.new('RGB', (1264, 920), COLORS)
    draw = ImageDraw.Draw(board)
    draw.text((16, 10), 'Original Crusader DE ground - names and appearance', font=font(27, True), fill='white')
    draw.text((16, 48), 'All samples enlarged 2x with nearest-neighbour. Original colours; no placed objects.', font=font(18), fill='white')
    for i, (key, label, base, description) in enumerate(ENTRIES):
        sample = field(key, base, report)
        sample.save(OUT / f'{key}_native_sample.png')
        x, y = 16+(i % 3)*416, 92+(i // 3)*274
        draw.text((x, y), label, font=font(22, True), fill='white')
        board.paste(sample.resize((384, 192), Image.Resampling.NEAREST), (x, y+34))
        draw.text((x, y+235), description, font=font(17), fill='#ede5cc')
        report['families'][key] = {'name': label, 'base': base, 'source_group': 'tile_land_macros',
            'sample_native_dimensions': [192, 96], 'display_scale': 2,
            'assembly': '8 spatial pitch variants, animation frame0' if key == 'pitch' else 'four4x4 macros'}
    board.save(OUT / 'original_ground_types.png')

    # Terrain surfaces only; excludes deposits, decorative rocks and other placeables.
    surfaces = [('tile_land8', [1, 9, 17, 25], 'Sloping ground', 'Height-brush top surfaces'),
                ('tile_chevrons', [1, 9, 17, 25], 'Raised terrain sides', 'Vertical sides beneath higher ground'),
                ('tile_rocks8', [1, 2, 5, 9], 'Impassable rock terrain', 'Rock brush pieces; separate from placed Big Rocks'),
                ('tile_cliffs', [1, 2, 3, 9], 'Cliff faces', 'Isolated cliff strips; not a connected cliff render')]
    board2 = Image.new('RGBA', (1120, 1160), COLORS)
    sd = ImageDraw.Draw(board2)
    sd.text((16, 10), 'Other ground surfaces - original Crusader DE', font=font(28, True), fill='white')
    sd.text((16, 48), 'All pieces enlarged 2x. No trees, shrubs, animals, decorative rocks or deposits.', font=font(18), fill='white')
    report['surfaces'] = {}
    for i, (group, ids, label, note) in enumerate(surfaces):
        x = 16+(i % 2)*552
        y = 100 if i < 2 else 350
        sd.text((x, y), label, font=font(24, True), fill='white')
        sd.text((x, y+38), note, font=font(15), fill='#ede5cc')
        heights = []
        for j, sid in enumerate(ids):
            im, ref = load(group, sid, report)
            im = im.resize((im.width*2, im.height*2), Image.Resampling.NEAREST)
            baseline = 330 if i < 2 else 1115
            assert im.height <= baseline-y-70 and im.width <= 130, (group, sid, im.size)
            board2.alpha_composite(im, (x+j*132, baseline-im.height))
            heights.append(im.height)
        report['surfaces'][group] = {'ids': ids, 'display_scale': 2, 'not_composed_connected_terrain': True}
    board2.convert('RGB').save(OUT / 'original_ground_surfaces.png')
    report['output_sha256'] = {p.name: sha(p) for p in OUT.glob('*.png') if p.name != 'pitch_probe.png'}
    (OUT/'manifest.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    target = Path.home() / 'Downloads/Crusader DE Ground Reference'
    target.mkdir(parents=True, exist_ok=True)
    for name in ('original_ground_types.png', 'original_ground_surfaces.png', 'manifest.json'):
        shutil.copy2(OUT/name, target/name)
    print(json.dumps({'families': list(report['families']), 'surfaces': list(report['surfaces']),
                      'scale': report['scale'], 'stock_png_hashes_verified': len(report['input_sha256'])-2}, indent=2))


if __name__ == '__main__':
    main()
