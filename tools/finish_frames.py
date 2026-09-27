"""Turn supersampled renders into game-size tile_land_macros frames and update the manifest.

Usage: py -3 tools/finish_frames.py <type> [--ss 4] [--target-l 90] [--theme byzantine]

Per frame: box-downsample to 64 x h, keep the diamond fully opaque (geometric 2:1 diamond with
two full-width middle rows, widths 4,8..60,64,64,60..4 from the bottom), allow render overhang only
in the upper half, apply the shade multiplier for offsets 0..19, and scale luminance so the block's
flat macros average the target. Writes build/themes/<theme>/tile_land_macros/<id>.png.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[1:]
TYPE = argv[0]
def arg(n, d):
    return argv[argv.index(n) + 1] if n in argv else d
SS = int(arg("--ss", "4"))
THEME = arg("--theme", "byzantine")
BLOCKS = {"oasis": 456, "earth": 304, "thick_scrub": 1192, "scrub": 760, "earth_stones": 152}
TARGET_L = {"oasis": 80, "earth": 128, "thick_scrub": 100, "scrub": 128, "earth_stones": 128}
BLOCK = BLOCKS[TYPE]
TL = float(arg("--target-l", TARGET_L[TYPE]))
OVER_DARK = float(arg("--over-dark", "0.9"))
OVER_TINT = float(arg("--over-tint", "0.5"))
OVER_GAMMA = float(arg("--over-gamma", "1.3"))
SHARPEN = float(arg("--sharpen", "0.6"))
SAT = float(arg("--sat", {"oasis": 1.1, "thick_scrub": 1.1, "earth": 0.85, "earth_stones": 0.85}.get(TYPE, 1.0)))
SHADE_MULT = [1.02, 0.93, 0.88, 0.77, 0.68]
SPECS = json.load(open(os.path.join(ROOT, "tools", "tile_land_macros_specs.json")))
src = os.path.join(ROOT, "work", "renders", TYPE)
out_dir = os.path.join(ROOT, "build", "themes", THEME, "tile_land_macros")
os.makedirs(out_dir, exist_ok=True)

def diamond(h):
    m = np.zeros((h, 64), bool); upper = np.zeros((h, 64), bool)
    for y in range(h):
        j = h - 1 - y
        if j < 16: w = 4 * (j + 1)
        elif j < 32: w = 4 * (32 - j)
        else: w = 0
        m[y, 32 - w // 2: 32 + w // 2] = True
        upper[y] = j >= 16
    return m, upper

def load(sid, h):
    im = np.asarray(Image.open(os.path.join(src, "%d.png" % sid))).astype(np.float64)
    im = im / (65535.0 if im.max() > 255 else 255.0)
    assert im.shape[:2] == (h * SS, 64 * SS), (sid, im.shape)
    # premultiply, then Lanczos-downsample each channel (keeps more blade contrast than a box)
    rgb = im[..., :3] * im[..., 3:4]
    chans = [rgb[..., 0], rgb[..., 1], rgb[..., 2], im[..., 3]]
    pre = np.stack([np.asarray(Image.fromarray(c.astype(np.float32), "F").resize((64, h), Image.LANCZOS))
                    for c in chans], 2).astype(np.float64)
    pre = np.clip(pre, 0, None); pre[..., 3] = np.clip(pre[..., 3], 0, 1)
    return pre

def fill_masked(pre, m):
    """Inside the diamond: un-premultiply; weak-coverage pixels take their neighbours' colour."""
    a = pre[..., 3]
    rgb = np.where(a[..., None] > 1e-4, pre[..., :3] / np.maximum(a[..., None], 1e-4), 0)
    good = m & (a > 0.97)
    todo = m & ~good
    for _ in range(8):
        if not todo.any(): break
        acc = np.zeros_like(rgb); cnt = np.zeros(a.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == dx == 0: continue
                g = np.roll(np.roll(good, dy, 0), dx, 1); c = np.roll(np.roll(rgb, dy, 0), dx, 1)
                acc += c * g[..., None]; cnt += g
        fix = todo & (cnt > 0)
        rgb[fix] = acc[fix] / cnt[fix][:, None]
        good = good | fix; todo = todo & ~fix
    return rgb

def gblur(x, sigma):
    r = int(3 * sigma + 1); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = np.pad(x, ((r, r), (r, r), (0, 0)), mode="edge")
    tmp = sum(k[i] * pad[:, i:i + x.shape[1]] for i in range(2 * r + 1))
    return sum(k[i] * tmp[i:i + x.shape[0]] for i in range(2 * r + 1))

def lum(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114])

frames = {}
for o in range(152):
    sid = BLOCK + 1 + o; h = SPECS[str(sid)]["h"]
    if not os.path.exists(os.path.join(src, "%d.png" % sid)):
        continue
    pre = load(sid, h)
    m, upper = diamond(h)
    rgb = fill_masked(pre, m)
    # mild unsharp mask on the opaque ground
    mf = m[..., None].astype(float)
    blur = gblur(rgb * mf, 0.9) / np.maximum(gblur(mf, 0.9), 1e-6)
    rgb = np.where(m[..., None], np.clip(rgb + SHARPEN * (rgb - blur), 0, None), rgb)
    out = np.zeros((h, 64, 4))
    out[m, :3] = rgb[m]; out[m, 3] = 1.0
    over = upper & ~m & (pre[..., 3] > 0.02)
    a = pre[..., 3]
    out[over, :3] = pre[over, :3] / a[over][:, None]; out[over, 3] = a[over]
    if over.any():
        # blade tips in the overhang are lighter than the ground they came from and draw a pale
        # fringe along every back edge when tiled: pull them to the frame's ground brightness
        # and thin their alpha a little
        kk = np.clip(lum(out[m, :3]).mean() / max(lum(out[over, :3]).mean(), 1e-6), 0.6, 1.0)
        out[over, :3] *= kk * OVER_DARK
        # tips are also desaturated; pull their colour toward the frame's mean ground colour
        out[over, :3] = (1 - OVER_TINT) * out[over, :3] + OVER_TINT * out[m, :3].mean(0)
        out[over, 3] = out[over, 3] ** OVER_GAMMA
    if SAT != 1.0:
        l = lum(out[..., :3])[..., None]
        out[..., :3] = np.clip(l + SAT * (out[..., :3] - l), 0, None)
    mult = SHADE_MULT[o // 4] if o < 20 else 1.0
    frames[sid] = (out, mult, m, o)

# luminance normalisation from the flat macro frames (offsets 36+), diamond pixels only
flat = [lum(f[0][f[2], :3]).mean() for f in frames.values() if f[3] >= 36]
k = (TL / 255.0) / np.mean(flat) if flat else 1.0
print("%s: mean L %.1f -> scale %.3f (target %.0f)" % (TYPE, np.mean(flat) * 255 if flat else -1, k, TL))

man_path = os.path.join(ROOT, "build", "themes", THEME, "manifest.json")
man = json.load(open(man_path)) if os.path.exists(man_path) else {"theme": THEME, "files": {}}
files = man["files"].setdefault("tile_land_macros", {})
for sid, (out, mult, m, o) in frames.items():
    out[..., :3] = np.clip(out[..., :3] * k * mult, 0, 1)
    img = Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")
    img.save(os.path.join(out_dir, "%d.png" % sid))
    sp = SPECS[str(sid)]
    files[str(sid)] = {"file": "tile_land_macros/%d.png" % sid, "w": 64, "h": sp["h"],
                       "pivotX": sp["pivotX"], "pivotY": sp["pivotY"]}
man["files"]["tile_land_macros"] = dict(sorted(files.items(), key=lambda kv: int(kv[0])))
json.dump(man, open(man_path, "w"), indent=1)
print("wrote", len(frames), "frames")
