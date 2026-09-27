"""Contact sheet: themed block next to the stock block, plus assembled macro groups.

Usage: py -3 tools/contact_sheet.py <type> <stock_crops_dir> [out.png] [--zoom 2]
Stock crops are only displayed for comparison; nothing is copied into theme output.
"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPE, STOCK = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else os.path.join(ROOT, "work", "sheets", TYPE + ".png")
ZOOM = int(sys.argv[sys.argv.index("--zoom") + 1]) if "--zoom" in sys.argv else 2
BLOCK = {"oasis": 456, "earth": 304, "thick_scrub": 1192, "scrub": 760, "earth_stones": 152}[TYPE]
OURS = os.path.join(ROOT, "build", "themes", "byzantine", "tile_land_macros")
BG = (58, 58, 58, 255)

def ours(i):
    p = os.path.join(OURS, "%d.png" % i)
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None
def stock(i):
    return Image.open(os.path.join(STOCK, "tile_land_macros_%03d.png" % i)).convert("RGBA")

def piece_order(n):
    return sorted([(r, c) for r in range(n) for c in range(n)], key=lambda rc: (rc[0] + rc[1], rc[0]))

def compose(ids, n, get):
    W = n * 64 + 8; H = n * 32 + 72
    out = Image.new("RGBA", (W, H), BG)
    for k, (r, c) in enumerate(piece_order(n)):
        im = get(ids[k])
        if im is None: continue
        cx = W // 2 + (c - r) * 32; cy = 64 + (r + c) * 16 + 16  # diamond centre
        out.alpha_composite(im, (cx - 32, cy - (im.height - 16)))
    return out

def grid(get, label):
    cols = 12; cw, ch = 68, 84
    rows = (152 + cols - 1) // cols
    im = Image.new("RGBA", (cols * cw, rows * ch + 14), BG); d = ImageDraw.Draw(im)
    d.text((2, 0), label, fill=(0, 0, 0, 255))
    for o in range(152):
        f = get(BLOCK + 1 + o)
        x = (o % cols) * cw + 2; y = (o // cols) * ch + 14
        if f is not None:
            im.alpha_composite(f, (x, y + ch - 12 - f.height))
        d.text((x, y + ch - 12), str(BLOCK + 1 + o), fill=(255, 255, 0, 255))
    return im

parts = []
parts.append((grid(stock, "stock %d-%d" % (BLOCK + 1, BLOCK + 152)), grid(ours, "byzantine %s" % TYPE)))
for n, off in ((2, 36), (3, 52), (4, 88)):
    s_row = [compose([BLOCK + 1 + off + p * n * n + k for k in range(n * n)], n, stock) for p in range(4)]
    o_row = [compose([BLOCK + 1 + off + p * n * n + k for k in range(n * n)], n, ours) for p in range(4)]
    parts.append((s_row, o_row))

def hcat(ims, gap=6):
    W = sum(i.width for i in ims) + gap * (len(ims) - 1); H = max(i.height for i in ims)
    o = Image.new("RGBA", (W, H), BG); x = 0
    for i in ims: o.alpha_composite(i, (x, 0)); x += i.width + gap
    return o
def vcat(ims, gap=6):
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    o = Image.new("RGBA", (W, H), BG); y = 0
    for i in ims: o.alpha_composite(i, (0, y)); y += i.height + gap
    return o

def field(get, N=12, seed=7):
    """N x N tiles filled with macro groups (4x4, 3x3, 2x2) and singles, same layout for both sets."""
    import random
    rng = random.Random(seed); ids = {}
    order = [(4, 88), (3, 52), (2, 36)]
    for r0 in range(N):
        for c0 in range(N):
            if (r0, c0) in ids: continue
            for n, off in order:
                if r0 + n <= N and c0 + n <= N and all((r0 + i, c0 + j) not in ids for i in range(n) for j in range(n)) and rng.random() < 0.7:
                    p = rng.randrange(4)
                    for k, (i, j) in enumerate(piece_order(n)):
                        ids[(r0 + i, c0 + j)] = BLOCK + 1 + off + p * n * n + k
                    break
            else:
                ids[(r0, c0)] = BLOCK + 1 + 28 + rng.randrange(8)
    W = N * 64 + 8; H = N * 32 + 80
    out = Image.new("RGBA", (W, H), BG)
    for (r, c) in sorted(ids, key=lambda rc: (rc[0] + rc[1], rc[0])):
        im = get(ids[(r, c)])
        if im is None: continue
        cx = W // 2 + (c - r) * 32; cy = 64 + (r + c) * 16 + 16
        out.alpha_composite(im, (cx - 32, cy - (im.height - 16)))
    return out

rows = [hcat([parts[0][0], parts[0][1]], 20)]
for s_row, o_row in parts[1:]:
    rows.append(hcat([hcat(s_row), hcat(o_row)], 20))
rows.append(hcat([field(stock), field(ours)], 20))
sheet = vcat(rows, 10)
if ZOOM > 1:
    sheet = sheet.resize((sheet.width * ZOOM, sheet.height * ZOOM), Image.NEAREST)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
sheet.save(OUT)
print(OUT, sheet.size)
