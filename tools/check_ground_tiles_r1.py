"""Independent payload, preservation and macro-neighbour checks; no live game."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import math

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT/'work/legacy_terrain/crusader'
WATER = ROOT.parent/'crusader-de-moats/_extracted'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rgba(p):
    return np.array(Image.open(p).convert('RGBA'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, default=ROOT/'work/ground_tiles_r1/final_candidate')
    args = parser.parse_args();out = args.candidate.resolve()
    m = json.loads((out/'manifest.json').read_text())
    inv = json.loads((NATIVE/'inventory.json').read_text())['sprites']
    frames = m['frames'];keys = {(f['group'], f['id']) for f in frames}
    assert len(frames) == len(keys) == 1949
    expected = {('tile_land_macros', base+i) for base in (153, 305, 457, 609, 761, 1193) for i in range(152)}
    expected |= {(g, i) for g in ('tile_land8', 'tile_chevrons') for i in range(1, 513)}
    expected |= {('tile_sea8', b+i) for b in (237, 269, 301) for i in range(4)} | {('tile_sea8', 333)}
    assert keys == expected, 'Missing/extra target frame'
    assert keys.isdisjoint({(p['group'], p['id']) for p in m['protected']}), 'Protected frame was replaced'
    assert m['ground_only'] and not m['installed'] and not m['runtime_compatible']
    tables = m['native_facing_tables']['indices']
    assert len(tables) == 4 and all(sorted(t) == list(range(16)) for t in tables)
    # Verify all logical rotations independently of the exporter. The table
    # selects the same physical 4x4 pieces from rotated logical map cells.
    ordered = sorted(itertools.product(range(4), repeat=2), key=lambda rc:(sum(rc), rc[0]))
    for rotation, table in zip((2, 3, 0, 1), tables):
        for r, c in itertools.product(range(4), repeat=2):
            rr, cc = r, c
            for i in range(rotation):
                rr, cc = 3-cc, rr
            assert ordered[table[r*4+c]] == (rr, cc)
    for rel, digest in m['input_sha256'].items():
        assert sha(ROOT/rel) == digest, f'Input changed: {rel}'
    assert sha(out/'frames.tsv') == m['table_sha256']
    rows = [r.split('\t') for r in (out/'frames.tsv').read_text().splitlines() if r and not r.startswith('#')]
    assert len(rows) == len(frames) and all(len(r) == 10 for r in rows)
    assert len({tuple(r[:2]) for r in rows}) == len(frames)
    arrays = {};height_alpha = 0;protected_pixels = 0;changed_bank = 0
    for f in frames:
        path = (out/f['file']).resolve();assert path.is_relative_to(out)
        assert sha(path) == f['sha256']
        a = rgba(path);arrays[(f['group'], f['id'])] = a
        assert a.shape == (f['h'], f['w'], 4)
        assert hashlib.sha256(a.tobytes()).hexdigest() == f['rgba_sha256']
        if f['group'] == 'tile_sea8':
            original = rgba(WATER/'crops/tile_sea8'/f'tile_sea8_{f["id"]:03}.png')
            assert hashlib.sha256(original.tobytes()).hexdigest() == f['source_rgba_sha256']
            mask_path = out/f['mask'];assert sha(mask_path) == f['mask_sha256']
            mask = np.array(Image.open(mask_path))
            assert np.array_equal(a[:, :, 3], original[:, :, 3]), 'Bank alpha changed'
            assert np.array_equal(a[mask == 0], original[mask == 0]), 'Protected bank pixel changed'
            # Every visibly green/blue native pixel must remain protected. This
            # verifies the conservative colour rule, not a semantic ground truth.
            rgb = original[:, :, :3].astype(int)
            water_toned = (rgb[:, :, 1] > rgb[:, :, 0]+2) | (rgb[:, :, 2] > rgb[:, :, 0]+2)
            assert np.array_equal(a[water_toned], original[water_toned])
            protected_pixels += int((mask == 0).sum())
            changed_bank += int(np.any(a != original, axis=2).sum())
        else:
            ref = inv[f'{f["group"]}/{f["id"]}']
            assert [f['w'], f['h']] == ref['image_size']
            assert f['pivot'] == ref['pivot'] and f['ppu'] == ref['ppu']
            if f['group'] != 'tile_land_macros':
                source = rgba(NATIVE/f['group']/f'{f["id"]:04}.png')
                assert np.array_equal(a[:, :, 3], source[:, :, 3]), 'Elevation silhouette changed'
                assert hashlib.sha256(source[:, :, 3].tobytes()).hexdigest() == f['alpha_sha256']
                height_alpha += 1
            else:
                # Deliberately flatten former mound frames while retaining their
                # canvas/base anchors. Any opacity above the flat tile is a defect.
                y, x = np.indices(a.shape[:2]);centre=f['h']*(1-f['pivot'][1])
                diamond = np.abs(x+.5-32)/32+np.abs(y+.5-centre)/16 <= 1.03125
                assert np.all(a[:, :, 3][diamond] == 255)
                assert np.all(a[:, :, 3][~diamond] == 0)
    # Group by actual target family base: repeated Rocky use must not merge
    # unrelated target brush layouts.
    macros = {}
    for base in (153, 305, 457, 609, 761, 1193):
        for f in frames:
            if f['group'] == 'tile_land_macros' and base <= f['id'] < base+152 and f['layout'].startswith('macro'):
                macros.setdefault((base, f['layout']), []).append(f)
    overlap_pixels = 0;overlap_pairs = 0
    for label, group in macros.items():
        placed = []
        for f in group:
            a = arrays[(f['group'], f['id'])]
            x = math.floor((f['c']-f['r'])*32-f['w']*f['pivot'][0]+1e-4)
            y = math.floor((f['r']+f['c'])*16-f['h']*(1-f['pivot'][1])+1e-4)
            placed.append((f, a, x, y))
        for (f, a, x, y), (g, b, u, v) in itertools.combinations(placed, 2):
            left, top, right, bottom = max(x, u), max(y, v), min(x+a.shape[1], u+b.shape[1]), min(y+a.shape[0], v+b.shape[0])
            if left >= right or top >= bottom:
                continue
            aa = a[top-y:bottom-y, left-x:right-x]
            bb = b[top-v:bottom-v, left-u:right-u]
            mask = (aa[:, :, 3] == 255) & (bb[:, :, 3] == 255)
            if mask.any():
                assert np.array_equal(aa[mask], bb[mask]), f'Continuous macro seam: {label} {f["id"]}/{g["id"]}'
                overlap_pairs += 1;overlap_pixels += int(mask.sum())
    assert len(macros) == 72 and overlap_pixels > 1000
    # Native 10x10 independently sampled and mixed-material placements: erode the
    # theoretical interior by two pixels and require zero opacity holes there.
    mixed = rgba(out/'mixed_families_native.png')
    y, x = np.indices(mixed.shape[:2]);dx=(x+.5-320)/32;dy=(y+.5-62)/16
    rr=(dy-dx)/2;cc=(dy+dx)/2
    interior=(rr>-.38)&(cc>-.38)&(rr<9.38)&(cc<9.38)
    assert np.all(mixed[:, :, 3][interior] == 255), 'Mixed independent tile coverage has holes'
    result = {'status': 'PASS', 'state': 'PROPOSED', 'installed': False,
              'scope': 'offline payload/geometry/preservation/native joins; no live draw routing',
              'frame_counts': dict(Counter(f['group'] for f in frames)),
              'target_frames': len(frames), 'height_alpha_exact': height_alpha,
              'flat_frames_fully_covered': 912, 'macro_groups': len(macros),
              'native_4x4_facing_tables_verified': 4,
              'equal_macro_overlap_pairs': overlap_pairs, 'equal_macro_overlap_pixels': overlap_pixels,
              'protected_bank_pixels_exact': protected_pixels, 'changed_bank_pixels': changed_bank,
              'green_blue_bank_pixels_unchanged': True,
              'protected_frames_excluded': len(m['protected']),
              'mixed_independent_tile_interior_opaque_pixels': int(interior.sum()),
              'author_review': 'pending', 'semantic_bank_masks': 'pending',
              'manifest_sha256': sha(out/'manifest.json')}
    (out/'checks.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
