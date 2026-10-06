"""Review continuous material AND arbitrary native tile arrangements, offline."""
from pathlib import Path
import hashlib, json, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_earth_r2'
ORDER = lambda n: sorted(((r, c) for r in range(n) for c in range(n)), key=lambda rc: (sum(rc), rc[0]))
MASK = np.zeros((32, 64), bool)
for y in range(32):
    width = 4 * (y + 1) if y < 16 else 4 * (32 - y)
    MASK[y, 32 - width // 2:32 + width // 2] = True


def crop(master, n, r, c):
    x = (n - 1 + c - r) * 32; y = (r + c) * 16
    a = np.array(master.crop((x, y, x + 64, y + 32)))
    a[:, :, 3] = MASK * 255; a[~MASK, :3] = 0
    return Image.fromarray(a)


def assemble(cells, size):
    out = Image.new('RGBA', (size * 64, size * 32))
    for r, c in ORDER(size):
        out.alpha_composite(cells[r, c], ((size - 1 + c - r) * 32, (r + c) * 16))
    return out


def layout(groups, mode, size=16):
    rng = random.Random(52731)
    used = set(); cells = {}; ids = {}; labels = {}
    for r, c in ORDER(size):
        if (r, c) in used: continue
        choices = [g for g in groups if
                   (g['size'] == 1 if mode == 'singles' else True) and
                   r + g['size'] <= size and c + g['size'] <= size and
                   not any((r + a, c + b) in used for a, b in ORDER(g['size']))]
        g = rng.choice(choices)
        if mode == 'macros':
            macros = [v for v in choices if v['size'] == 4]
            if macros: g = rng.choice(macros)
        for off, a, b in g['pieces']:
            rc = r + a, c + b; sid = 305 + off
            cells[rc] = Image.open(OUT / f'frames/{sid:04d}.png').convert('RGBA')
            ids[rc] = sid; labels[rc] = f'{r},{c}'
            used.add(rc)
    return assemble(cells, size), ids, labels


def seam_measure(im, labels, size):
    """Adjacent RGB differences: patch joins versus other pixel neighbours.

    Pixel world coordinates allow an objective seam check without comparing
    arbitrary diagonal strips to unmatched areas. This does not certify art.
    """
    arr = np.array(im).astype(float)
    y, x = np.indices(arr.shape[:2]); xf = x + .5; yf = y + .5
    c = np.floor(yf / 32 + (xf - size * 32) / 64).astype(int)
    r = np.floor(yf / 32 - (xf - size * 32) / 64).astype(int)
    valid = (r >= 0) & (c >= 0) & (r < size) & (c < size) & (arr[:, :, 3] == 255)
    label = np.full(r.shape, -1, int)
    unique = {v: i for i, v in enumerate(sorted(set(labels.values())))}
    for rc, name in labels.items(): label[(r == rc[0]) & (c == rc[1])] = unique[name]
    seam, interior = [], []
    for axis in (0, 1):
        a = [slice(None), slice(None)]; b = a.copy()
        a[axis] = slice(0, -1); b[axis] = slice(1, None)
        a, b = tuple(a), tuple(b)
        ok = valid[a] & valid[b]
        delta = np.mean(np.abs(arr[a][:, :, :3] - arr[b][:, :, :3]), axis=2)
        seam.extend(delta[ok & (label[a] != label[b])].tolist())
        interior.extend(delta[ok & (label[a] == label[b])].tolist())
    return {'join_rgb_difference': float(np.mean(seam)),
            'interior_rgb_difference': float(np.mean(interior)),
            'join_to_interior_ratio': float(np.mean(seam) / np.mean(interior)),
            'join_sample_count': len(seam)}


def tile_period_correlation(im):
    """Detect the complained-of repeat at either one-tile screen translation."""
    arr = np.array(im).astype(float)
    luma = arr[:, :, :3] @ np.array([.299, .587, .114])
    low = np.array(Image.fromarray(luma.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)))
    detail = luma - low
    interior = np.array(im.getchannel('A').filter(ImageFilter.MinFilter(33))) == 255
    scores = []
    for dx, dy in ((32, 16), (-32, 16)):
        ya, yb = slice(0, -dy), slice(dy, None)
        xa, xb = (slice(0, -dx), slice(dx, None)) if dx > 0 else (slice(-dx, None), slice(0, dx))
        valid = interior[ya, xa] & interior[yb, xb]
        a, b = detail[ya, xa][valid], detail[yb, xb][valid]
        scores.append(float(np.corrcoef(a, b)[0, 1]))
    return scores


def main():
    manifest = json.loads((OUT / 'render_manifest.json').read_text())
    for p, h in manifest['inputs'].items():
        assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h, p
    checks = []; frame_dir = OUT / 'frames'; frame_dir.mkdir(exist_ok=True)
    reconstruction = []
    for g in manifest['groups']:
        n = g['size']
        master = Image.open(OUT / f"raw/{g['key']}.png").convert('RGBA').resize((n * 64, n * 32), Image.Resampling.LANCZOS)
        cells = {}
        for off, r, c in g['pieces']:
            sid = 305 + off
            x = (n - 1 + c - r) * 32; y = (r + c) * 16
            assert np.all(np.array(master.crop((x, y, x + 64, y + 32)))[:, :, 3][MASK] == 255), 'Overscan must cover every ground pixel'
            im = crop(master, n, r, c); cells[r, c] = im
            im.save(frame_dir / f'{sid:04d}.png')
            checks.append({'id': sid, 'w': 64, 'h': 32, 'pivot': [.5, 16.5 / 32],
                           'ground_holes': 0, 'sha256': hashlib.sha256((frame_dir / f'{sid:04d}.png').read_bytes()).hexdigest()})
        rebuilt = np.array(assemble(cells, n)); ref = np.array(master)
        # All displayed soil pixels must recover the continuous source exactly.
        opaque = rebuilt[:, :, 3] == 255
        err = int(np.max(np.abs(rebuilt[:, :, :3].astype(int)[opaque] - ref[:, :, :3].astype(int)[opaque])))
        assert err == 0
        reconstruction.append({'group': g['key'], 'max_rgb_error': err})
    assert len(checks) == 152
    fields = {}; stats = {}
    for mode in ('macros', 'mixed', 'singles'):
        im, ids, labels = layout(manifest['groups'], mode)
        im.save(OUT / f'{mode}_native.png')
        im.resize((2048, 1024), Image.Resampling.NEAREST).save(OUT / f'{mode}_2x.png')
        fields[mode] = im; stats[mode] = seam_measure(im, labels, 16)
        (OUT / f'{mode}_layout.json').write_text(json.dumps({f'{r},{c}': v for (r, c), v in ids.items()}, indent=2))
    for period in ('1_2', '2_4'):
        master = Image.open(OUT / f'raw/continuous_{period}.png').convert('RGBA').resize((1024, 512), Image.Resampling.LANCZOS)
        continuous = assemble({(r, c): crop(master, 16, r, c) for r, c in ORDER(16)}, 16)
        continuous.save(OUT / f'continuous_{period}_native.png')
    old_master = Image.open(ROOT / 'work/dirt_earth_r1/raw/sun_soaked/continuous_master.png').convert('RGBA').resize((512, 256), Image.Resampling.LANCZOS)
    old_field = assemble({(r, c): crop(old_master, 8, r, c) for r, c in ORDER(8)}, 8)
    repeat = {'rejected_r1': tile_period_correlation(old_field),
              'r2_mixed': tile_period_correlation(fields['mixed']),
              'r2_singles': tile_period_correlation(fields['singles'])}
    # These gates address this round's observed failure, not universal art rules.
    assert all(v['join_to_interior_ratio'] < 1.25 for v in stats.values()), stats
    assert max(repeat['r2_mixed'] + repeat['r2_singles']) < .3, repeat
    font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 22)
    small = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 17)
    board = Image.new('RGB', (1536, 680), '#797467'); d = ImageDraw.Draw(board)
    d.text((16, 10), 'Bare Earth - anti-repeat material and independent tile test', font=font, fill='white')
    # Same area, native-size comparison; R1 remains an untouched rejected reference.
    old = Image.open(ROOT / 'work/dirt_earth_r1/sun_soaked_earth.png').convert('RGB').resize((544, 330), Image.Resampling.NEAREST)
    board.paste(old.crop((16, 45, 528, 301)), (0, 87))
    d.text((12, 53), 'Rejected: photograph repeats every tile', font=small, fill='white')
    for i, mode in enumerate(('mixed', 'singles'), 1):
        im, _, _ = layout(manifest['groups'], mode, size=8)
        board.paste(im, (512 * i, 87), im)
        d.text((512 * i + 12, 53), 'New: mixed patches' if mode == 'mixed' else 'New: randomly placed single tiles', font=small, fill='white')
    d.text((16, 375), 'New soil detail at 2x nearest-neighbour enlargement', font=small, fill='white')
    detail = fields['mixed'].crop((352, 160, 672, 272)).resize((640, 224), Image.Resampling.NEAREST)
    board.paste(detail, (16, 411), detail)
    d.text((690, 437), 'Downloaded Dirt material; larger, varied sampling.', font=small, fill='white')
    d.text((690, 470), 'Flat ground. No grass. Sun-soaked lighting.', font=small, fill='white')
    d.text((690, 503), '152 native pieces; source images unchanged.', font=small, fill='white')
    d.text((690, 551), 'PROPOSED - not installed; houses remain paused.', font=small, fill='white')
    board.save(OUT / 'dirt_earth_r2_review.png')
    result = {'state': 'PROPOSED', 'installed': False, 'frames': checks,
              'exact_patch_reconstruction': reconstruction, 'random_layout_join_measurements': stats,
              'one_tile_detail_correlation': repeat}
    (OUT / 'checks.json').write_text(json.dumps(result, indent=2) + '\n')
    target = Path.home() / 'Downloads/Byzantine Bare Dirt Earth R2'; target.mkdir(exist_ok=True)
    for name in ('dirt_earth_r2_review.png', 'mixed_native.png', 'singles_native.png', 'checks.json'):
        shutil.copy2(OUT / name, target / name)
    print(json.dumps(stats, indent=2))
    print(json.dumps(repeat, indent=2))
    print('152 frames; 48 exact patch reconstructions; preview only, not installed')


if __name__ == '__main__': main()
