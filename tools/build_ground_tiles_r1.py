"""Export a ground-only candidate from frozen R3 fields; never install or launch.

Original ground is sampled at native resolution, not rerendered or sharpened per
tile. Native elevation silhouettes/anchors and protected bank pixels are retained.
All locally derived Firefly pixels stay in ignored work/. Requires Pillow/NumPy.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import shutil
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from check_asset_provenance import check
from finish_mediterranean_terrain_r2 import blur
from preview_native_ground_reference_r1 import font, order, verify_table

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'work/legacy_terrain/crusader'
BASE = ROOT / 'work/terrain_soil_r3'
WATER = ROOT.parent / 'crusader-de-moats/_extracted'
GM = {'tile_land_macros': 55, 'tile_land8': 2, 'tile_chevrons': 3,
      'tile_cliffs': 9, 'tile_sea8': 5}
# Both stony native brushes use the approved rocky field in this first candidate;
# their different sampling phases avoid an unreviewed sixth material recipe.
FAMILIES = [('earth', 305, 'earth'), ('earth_stones', 153, 'rocky'),
            ('scrub', 761, 'scrub'), ('thick_scrub', 1193, 'thick_scrub'),
            ('oasis', 457, 'oasis'), ('driven_sand', 609, 'rocky')]
BANK_IDS = [b+i for b in (237, 269, 301) for i in range(4)] + [333]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rgba_sha(a):
    return hashlib.sha256(np.asarray(a, dtype=np.uint8).tobytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def phase(label):
    v = hashlib.sha256(label.encode()).digest()
    # All projected cuts stay away from the finite field's filtered outer edges.
    return 116 + v[0] % 252, 62 + v[1] % 100


def native_facing_tables(inventory):
    path = Path(inventory['source']).parent/'Plugins/x86_64/CrusaderDE.dll'
    data = path.read_bytes();pe = struct.unpack_from('<I', data, 0x3c)[0]
    count = struct.unpack_from('<H', data, pe+6)[0]
    header = pe+24+struct.unpack_from('<H', data, pe+20)[0]
    rva = 0x2d4b00
    for i in range(count):
        vs, va, size, off = struct.unpack_from('<4I', data, header+i*40+8)
        if va <= rva < va+vs:
            values = struct.unpack_from('<64I', data, off+rva-va)
            tables = [list(values[j:j+16]) for j in range(0, 64, 16)]
            transforms = [lambda r,c:(3-r,3-c), lambda r,c:(c,3-r),
                          lambda r,c:(r,c), lambda r,c:(3-c,r)]
            for table, transform in zip(tables, transforms):
                assert table == [order(4).index(transform(r,c)) for r in range(4) for c in range(4)]
            return {'rva': hex(rva), 'dll_sha256': sha(path), 'indices': tables,
                    'logical_rotations_degrees': [180, 270, 0, 90]}
    raise ValueError('Native facing tables not found')


def sample(field, x, y):
    """Native pixel lookup only; no repeated resampling of approved detail."""
    xi = np.rint(x).astype(int)
    yi = np.rint(y).astype(int)
    assert xi.min() >= 4 and xi.max() < field.shape[1]-4
    assert yi.min() >= 4 and yi.max() < field.shape[0]-4
    return field[yi, xi, :3]


def layouts():
    for off in range(36):
        yield f'single_{off}', [(off, 0, 0)]
    for n, start in ((2, 36), (3, 52), (4, 88)):
        for p in range(4):
            yield f'macro_{n}_{p}', [(start+p*n*n+i, r, c) for i, (r, c) in enumerate(order(n))]


def native(group, sid, inventory, report):
    path = NATIVE/group/f'{sid:04}.png'
    ref = inventory['sprites'][f'{group}/{sid}']
    a = np.array(Image.open(path).convert('RGBA'))
    assert tuple(a.shape[1::-1]) == tuple(ref['image_size'])
    assert rgba_sha(a) == ref['rgba_sha256']
    report['input_sha256'][path.relative_to(ROOT).as_posix()] = sha(path)
    return a, ref


def write_frame(out, group, sid, a, ref, method, report, **extra):
    p = out/group/f'{sid:04}.png'
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(p)
    record = {'group': group, 'gm': GM[group], 'id': sid,
              'file': p.relative_to(out).as_posix(), 'w': a.shape[1], 'h': a.shape[0],
              'pivot': ref['pivot'], 'ppu': ref['ppu'], 'method': method,
              'sha256': sha(p), 'rgba_sha256': rgba_sha(a), **extra}
    report['frames'].append(record)
    return record


def flat(field, ref, anchor, r, c, shade):
    w, h = ref['image_size']
    y, x = np.indices((h, w))
    centre = h-ref['pivot'][1]*h
    xx = x + .5 - 32
    yy = y + .5 - centre
    # A one-pixel inclusive raster boundary overlaps adjacent ground, avoiding
    # transparent hairlines. Native canvas and anchor retain tall padding only.
    mask = np.abs(xx)/32 + np.abs(yy)/16 <= 1.03125
    rgb = sample(field, anchor[0]+(c-r)*32+xx,
                 anchor[1]+(r+c)*16+yy)
    a = np.zeros((h, w, 4), dtype=np.uint8)
    a[:, :, :3] = np.rint(rgb.astype(float)*shade).clip(0, 255)
    a[:, :, 3] = mask.astype(np.uint8)*255
    return a


def alpha_blur_luma(a, radius=3):
    alpha = a[:, :, 3].astype(float)/255
    lum = a[:, :, :3] @ np.array([.2126, .7152, .0722])
    num = blur(lum*alpha, radius)
    den = blur(alpha, radius)
    return num/np.maximum(den, .001), alpha


def elevation(a, earth, group, sid):
    """Use approved earth detail and native broad relief, exact native alpha.

    Slope column spans map back to the flat diamond. Vertical banks sample at
    native grain scale rather than stretching a small texture down a tall face.
    """
    h, w = a.shape[:2]
    y, x = np.indices((h, w))
    xx = x + .5 - 32
    span = np.maximum(1., 16*(1-np.abs(xx)/32))
    lo = np.zeros(w); hi = np.zeros(w)
    for col in range(w):
        rows = np.flatnonzero(a[:, col, 3] > 32)
        lo[col], hi[col] = (rows[0], rows[-1]) if len(rows) else (0, h-1)
    if group == 'tile_land8':
        fraction = np.clip((y-lo[None, :])/np.maximum(hi-lo, 1)[None, :], 0, 1)
        yy = (fraction*2-1)*span
    else:
        yy = y - h/2
    ox, oy = phase(f'{group}_{(sid-1)%64}')
    rgb = sample(earth, ox+xx, oy+yy).astype(float)
    broad, alpha = alpha_blur_luma(a)
    middle = np.median(broad[alpha > .95])
    shade = np.clip(broad/max(middle, 1), .65, 1.24)
    # Existing light/slope modulation remains native; retain only broad local
    # relief here, not the former sandy grain or colour.
    out = a.copy()
    out[:, :, :3] = np.rint(rgb*shade[:, :, None]).clip(0, 255)
    out[alpha == 0, :3] = a[alpha == 0, :3]
    return out


def bank_edit(a, earth, sid):
    """Conservative warm-soil mask; protected pixels remain exactly unchanged.

    Colour thresholds nominate editable soil, not proof of semantic water
    segmentation. The mask is emitted for visual review before integration.
    """
    rgb = a[:, :, :3].astype(float)
    warm = np.minimum(rgb[:, :, 0]-rgb[:, :, 1]-8,
                      rgb[:, :, 0]-rgb[:, :, 2]-16)
    seed = (warm > 0) & (a[:, :, 3] >= 240)
    eroded = np.array(Image.fromarray(seed.astype('uint8')*255).filter(ImageFilter.MinFilter(3))) > 0
    weight = np.clip(warm/12, 0, 1)*eroded
    y, x = np.indices(a.shape[:2])
    ox, oy = phase(f'bank_{sid}')
    earth_rgb = sample(earth, ox+x-32, oy+y-a.shape[0]/2)
    broad, alpha = alpha_blur_luma(a, 2)
    median = np.median(broad[weight > .5]) if (weight > .5).any() else 150
    shade = np.clip(broad/max(median, 1), .76, 1.12)
    target = earth_rgb.astype(float)*shade[:, :, None]
    out = a.copy()
    out[:, :, :3] = np.rint(rgb*(1-weight[:, :, None]) + target*weight[:, :, None]).clip(0, 255)
    out[weight == 0] = a[weight == 0]
    return out, weight


def soil_only(earth):
    """Remove the field's 2% cover from vertical soil faces only.

    Copy nearby approved exposed-soil pixels, without altering flat exports.
    The rendered coverage field supplies the mask; no new texture is imported.
    """
    coverage = np.array(Image.open(BASE/'earth_soil_coverage.png'))
    usable = coverage >= 248
    result = earth.copy(); missing = ~usable
    for radius in range(1, 33):
        if not missing.any():
            break
        for dy, dx in ((radius, 0), (-radius, 0), (0, radius), (0, -radius),
                       (radius, radius), (-radius, radius), (radius, -radius), (-radius, -radius)):
            donor = np.roll(np.roll(usable, dy, 0), dx, 1)
            take = missing & donor
            shifted = np.roll(np.roll(earth, dy, 0), dx, 1)
            result[take] = shifted[take]; missing[take] = False
    assert not missing.any(), 'Unresolved exposed-soil donors'
    return result


def assemble(frames, base, cells, inventory, out):
    board = Image.new('RGBA', (640, 384))
    by_id = {(f['group'], f['id']): f for f in frames}
    for r, c, sid in sorted(cells, key=lambda p: (p[0]+p[1], p[0])):
        f = by_id[('tile_land_macros', sid)]
        im = Image.open(out/f['file']).convert('RGBA')
        x = math.floor(320+(c-r)*32-f['w']*f['pivot'][0]+1e-4)
        y = math.floor(62+(r+c)*16-f['h']*(1-f['pivot'][1])+1e-4)
        board.alpha_composite(im, (x, y))
    return board


def reviews(out, report, inventory):
    board = Image.new('RGB', (1280, 1310), '#716956');d = ImageDraw.Draw(board)
    d.text((16, 10), 'Ground-only export candidate — native pixel detail at 2x', font=font(25, True), fill='white')
    d.text((16, 47), 'Approved R3 palette; original anchors. No game installation.', font=font(17), fill='white')
    fields = {}
    for i, (key, base, source) in enumerate(FAMILIES):
        cells = [(r0+r, c0+c, base+88+p*16+j)
                 for p, (r0, c0) in enumerate(((0, 0), (0, 4), (4, 0), (4, 4)))
                 for j, (r, c) in enumerate(order(4))]
        field = assemble(report['frames'], base, cells, inventory, out)
        field.save(out/f'{key}_joined.png')
        fields[key] = field
        patch = field.crop((160, 90, 480, 246))
        patch = patch.resize((640, 312), Image.Resampling.NEAREST)
        x, y = i%2*640, 88+(i//2)*400
        d.text((x+16, y), key.replace('_', ' ').title(), font=font(22, True), fill='white')
        board.paste(patch, (x, y+38), patch)
    board.save(out/'flat_ground_review.png')
    # Interleaved material families, plus independently sampled singles: neither
    # depends on reassembling a source patch in its original order.
    mixed = []
    for r in range(10):
        for c in range(10):
            key, base, source = FAMILIES[min(c//2, 4)]
            off = (r*13+c*7) % 16
            mixed.append((r, c, base+off))
    im = assemble(report['frames'], 0, mixed, inventory, out)
    im.save(out/'mixed_families_native.png')
    backdrop = Image.new('RGBA', im.size, '#716956');backdrop.alpha_composite(im)
    backdrop.resize((1280, 768), Image.Resampling.NEAREST).convert('RGB').save(out/'mixed_families_review.png')
    hboard = Image.new('RGB', (1160, 800), '#716956');d = ImageDraw.Draw(hboard)
    d.text((16, 10), 'Elevation: native sandy art / shared-earth candidate', font=font(25, True), fill='white')
    d.text((16, 48), 'Native silhouettes, alpha and pivots retained. Connected-map review remains pending.', font=font(16), fill='white')
    for row, group in enumerate(('tile_land8', 'tile_chevrons')):
        y = 90+row*270
        d.text((16, y), group, font=font(21, True), fill='white')
        for col, sid in enumerate((1, 17, 65, 129, 257, 481)):
            for side, root in enumerate((NATIVE, out)):
                tile = Image.open(root/group/f'{sid:04}.png').convert('RGBA')
                tile = tile.resize((128, tile.height*2), Image.Resampling.NEAREST)
                x = 16+col*188
                gap = 105 if group == 'tile_land8' else 164
                hboard.paste(tile, (x, y+30+side*gap), tile)
            label_y = y+244 if group == 'tile_land8' else y+354
            d.text((16+col*188, label_y), str(sid), font=font(14), fill='white')
    hboard.save(out/'elevation_review.png')
    banks = Image.new('RGB', (1280, 930), '#716956');d = ImageDraw.Draw(banks)
    d.text((16, 10), 'Bank edits: original / editable-soil mask / candidate', font=font(25, True), fill='white')
    d.text((16, 48), 'Black mask areas are protected pixel-for-pixel; semantic mask review still required.', font=font(16), fill='white')
    for row, sid in enumerate((237, 269, 301, 333, 565, 597, 629, 661)):
        meta = report['water_metadata'][str(sid)]
        original = Image.open(WATER/'crops/tile_sea8'/f'tile_sea8_{sid:03}.png').convert('RGBA')
        mask_path = out/'masks/tile_sea8'/f'{sid:04}.png'
        mask = Image.open(mask_path).convert('RGB') if sid in BANK_IDS else Image.new('RGB', original.size)
        result = Image.open(out/'tile_sea8'/f'{sid:04}.png').convert('RGBA') if sid in BANK_IDS else original.copy()
        y = 90+row*102
        d.text((16, y+20), str(sid), font=font(18, True), fill='white')
        for col, tile in enumerate((original, mask, result)):
            tile = tile.resize((tile.width*2, tile.height*2), Image.Resampling.NEAREST)
            banks.paste(tile, (100+col*360, y), tile if tile.mode == 'RGBA' else None)
    banks.save(out/'bank_preservation_review.png')
    all_banks = Image.new('RGB', (1260, 870), '#716956');d = ImageDraw.Draw(all_banks)
    d.text((16, 10), 'Every edited bank — original / soil mask / result', font=font(25, True), fill='white')
    d.text((16, 48), '13 frames. Water-toned pixels and native alpha are unchanged.', font=font(17), fill='white')
    for index, sid in enumerate(BANK_IDS):
        x, y = (index%3)*420+12, 90+(index//3)*150
        d.text((x, y), str(sid), font=font(18, True), fill='white')
        for col, path in enumerate((WATER/'crops/tile_sea8'/f'tile_sea8_{sid:03}.png',
                                    out/'masks/tile_sea8'/f'{sid:04}.png', out/'tile_sea8'/f'{sid:04}.png')):
            tile = Image.open(path)
            if col == 1:
                tile = tile.convert('RGB')
            else:
                tile = tile.convert('RGBA')
            tile = tile.resize((128, tile.height*2), Image.Resampling.NEAREST)
            all_banks.paste(tile, (x+col*134, y+30), tile if col != 1 else None)
    all_banks.save(out/'all_bank_masks_review.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT/'work/ground_tiles_r1/final_candidate')
    args = parser.parse_args();out = args.out.resolve()
    assert out.is_relative_to(ROOT/'work'), 'Output must stay in ignored work/'
    out.mkdir(parents=True, exist_ok=True)
    inventory = read_json(NATIVE/'inventory.json')
    baseline = read_json(BASE/'manifest.json')
    source = read_json(ROOT/'work/mediterranean_rocky_r2/manifest.json')
    report = {'schema': 'ground_only_candidate/1', 'state': 'PROPOSED', 'installed': False,
              'approved_appearance_commit': '29c682c', 'ground_only': True,
              'runtime_compatible': False, 'input_sha256': {}, 'frames': [],
              'native_macro_table': verify_table(), 'provenance': {},
              'native_facing_tables': native_facing_tables(inventory),
              'protected': [], 'water_metadata': {},
              'limits': ['Candidate bank masks need semantic review.',
                         'Native draw routing and in-game joins not tested.',
                         'Existing runtime needs GM5 support and package integration; not installed.',
                         'Finite approved fields; no new production overscan render this round.']}
    fields = {}
    for key in ('earth', 'rocky', 'scrub', 'thick_scrub', 'oasis'):
        path = BASE/f'{key}_native.png'
        assert sha(path) == baseline['families'][key]['output_sha256'], f'Approved field changed: {key}'
        fields[key] = np.array(Image.open(path).convert('RGBA'))
        assert fields[key].shape == (256, 512, 4)
        report['input_sha256'][path.relative_to(ROOT).as_posix()] = sha(path)
        report['provenance'][key] = check(read_json(ROOT/source['manifests'][key]))
    for path in (Path(__file__), ROOT/'tools/check_asset_provenance.py',
                 ROOT/'tools/finish_mediterranean_terrain_r2.py',
                 ROOT/'tools/preview_native_ground_reference_r1.py',
                 BASE/'manifest.json', NATIVE/'inventory.json'):
        report['input_sha256'][path.relative_to(ROOT).as_posix()] = sha(path)
    for key, base, src in FAMILIES:
        for label, pieces in layouts():
            # Macro source phase depends on source family, not on target brush.
            # All pieces in one macro share a continuous field lookup.
            anchor = phase(f'{key}_{label}')
            if len(pieces) > 1:
                # 4x4 spans need 96 extra pixels in each direction.
                anchor = (256, 68+int(label.rsplit('_', 1)[1])*20)
            for off, r, c in pieces:
                a, ref = native('tile_land_macros', base+off, inventory, report)
                shade = .86 if 16 <= off < 20 else 1.
                tile = flat(fields[src], ref, anchor, r, c, shade)
                write_frame(out, 'tile_land_macros', base+off, tile, ref, 'flat_r3_native_lookup', report,
                            source_family=src, layout=label, r=r, c=c, anchor=list(anchor), shade=shade)
    bare_soil = soil_only(fields['earth'])
    report['input_sha256']['work/terrain_soil_r3/earth_soil_coverage.png'] = sha(BASE/'earth_soil_coverage.png')
    for group in ('tile_land8', 'tile_chevrons'):
        for sid in range(1, 513):
            a, ref = native(group, sid, inventory, report)
            tile = elevation(a, fields['earth'] if group == 'tile_land8' else bare_soil, group, sid)
            write_frame(out, group, sid, tile, ref, 'earth_detail_native_relief', report,
                        native_rgba_sha256=ref['rgba_sha256'], alpha_sha256=ref['alpha_sha256'])
    water_rows = read_json(WATER/'sprites/tile_sea8.json')
    lookup = {int(f['name'].rsplit(' ', 1)[1]): f for f in water_rows}
    for sid in (237, 269, 301, 333, 565, 597, 629, 661):
        meta = lookup[sid]
        report['water_metadata'][str(sid)] = {'rect': meta['rect'],
                                             'pivot': [meta['pivot']['x'], meta['pivot']['y']], 'ppu': 64}
    for sid in BANK_IDS:
        path = WATER/'crops/tile_sea8'/f'tile_sea8_{sid:03}.png'
        a = np.array(Image.open(path).convert('RGBA'));meta = lookup[sid]
        ref = {'pivot': [meta['pivot']['x'], meta['pivot']['y']], 'ppu': 64}
        report['water_metadata'][str(sid)] = {'rect': meta['rect'], **ref}
        tile, weight = bank_edit(a, fields['earth'], sid)
        p = out/'masks/tile_sea8'/f'{sid:04}.png';p.parent.mkdir(parents=True, exist_ok=True)
        # Store the exact integer mask used by verification: zero means entirely
        # protected, including water-toned, transparent and boundary pixels.
        mask = np.ceil(weight*255).astype('uint8');Image.fromarray(mask).save(p)
        record = write_frame(out, 'tile_sea8', sid, tile, ref, 'conservative_warm_soil_only', report,
                            mask=p.relative_to(out).as_posix(), mask_sha256=sha(p),
                            source_rgba_sha256=rgba_sha(a), source_file_sha256=sha(path),
                            protected_pixel_count=int((mask == 0).sum()), changed_pixel_count=int(np.any(tile != a, axis=2).sum()))
    for first, count, label in ((1, 152, 'Marsh'), (913, 152, 'Beach'), (1065, 128, 'Pitch'), (1345, 304, 'Retained unused terrain')):
        for sid in range(first, first+count):
            ref = inventory['sprites'][f'tile_land_macros/{sid}']
            report['protected'].append({'group': 'tile_land_macros', 'id': sid, 'family': label,
                                        'rgba_sha256': ref['rgba_sha256']})
    # Resources, large rocks, crags, cliff/waterfall artwork and all sea shore
    # remain at their current appearance in this candidate. Do not copy them
    # indiscriminately from mixed native groups or touch the existing package.
    for group in ('tile_rocks8', 'tile_cliffs', 'tile_land3', 'tile_land_and_stones', 'rock_chips'):
        report['protected'].extend({'group': group, 'id': int(key.split('/')[1]),
                                    'family': 'Preserve existing appearance', 'rgba_sha256': ref['rgba_sha256']}
                                   for key, ref in inventory['sprites'].items() if key.startswith(group+'/'))
    for group in ('tile_sea8', 'tile_sea_new_01', 'tile_sea_shore'):
        path = WATER/'sprites'/f'{group}.json'
        if not path.exists():
            raise ValueError(f'Water inventory missing: {path.name}')
        for meta in read_json(path):
            sid = int(meta['name'].rsplit(' ', 1)[1])
            if group == 'tile_sea8' and sid in BANK_IDS:
                continue
            report['protected'].append({'group': group, 'id': sid, 'family': 'Native water/shore unchanged'})
    lines = ['# ground-only candidate; PROPOSED, not installed', '# targetGM targetID sourceGM sourceID file w h pivotX pivotY ppu']
    for f in report['frames']:
        lines.append('\t'.join(map(str, [f['gm'], f['id'], 0, 0, f['file'], f['w'], f['h'], *f['pivot'], f['ppu']])))
    (out/'frames.tsv').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    report['table_sha256'] = sha(out/'frames.tsv')
    reviews(out, report, inventory)
    report['review_sha256'] = {p.name: sha(p) for p in out.glob('*review.png')}
    (out/'manifest.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    target = Path.home()/'Downloads/Byzantine Ground Tiles R1';target.mkdir(parents=True, exist_ok=True)
    for name in (*report['review_sha256'], 'manifest.json'):
        shutil.copy2(out/name, target/name)
    print(json.dumps({'frames': len(report['frames']), 'protected_records': len(report['protected']),
                      'state': report['state'], 'installed': False, 'output': out.relative_to(ROOT).as_posix()}))


if __name__ == '__main__':
    main()
