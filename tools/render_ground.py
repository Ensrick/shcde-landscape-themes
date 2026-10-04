"""Render Byzantine replacement frames for one tile_land_macros ground block.

Run inside Blender (background):
  blender -b --factory-startup -P tools/render_ground.py -- --type oasis [--only 457,458] [--ss 4]

Writes supersampled RGBA renders to work/renders/<type>/<spriteId>.png; tools/finish_frames.py
turns them into the game-size frames.

Block layout (0-based offsets inside a 152-frame block, from FUN_1800650c0 in CrusaderDE.dll):
  0..19   singles by shade (5 shades x 4), raised mounds, shade 3 bright .. 7 dark
  20..35  shade-2 singles (edge set 20..27, interior set 28..35), raised mounds
  36..51  2x2 macros, 4 patterns x 4 pieces
  52..87  3x3 macros, 4 patterns x 9 pieces
  88..151 4x4 macros, 4 patterns x 16 pieces
Pieces are numbered in draw order: sorted by (row + col, row); screen x = 32 * (col - row),
screen y (down) = 16 * (row + col). The mirror choice (col - row vs row - col) is inferred from
stock seam continuity, see docs/ground_render.md.
"""
import bpy, bmesh, json, math, os, random, sys, zlib
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets_src")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

TYPE = arg("--type", "oasis")
SS = int(arg("--ss", "4"))
ONLY = set(int(x) for x in arg("--only", "").split(",") if x)
SAMPLES = int(arg("--samples", "24"))

S = 1.0                      # tile side, metres
PPU = 64.0 / (S * math.sqrt(2.0))  # final pixels per metre on the image plane
ELEV = math.radians(30.0)    # 2:1 dimetric view
ZPX = PPU * math.cos(ELEV)   # pixels per metre of height

MIN_SQUASH = float(arg("--min-squash", "0.5"))
SHADE_MULT = [1.02, 0.93, 0.88, 0.77, 0.68]   # measured stock mean-luminance ratio, shades 3..7

def gm(name, variants):
    return [(name, v) for v in variants]

GRASS_ALL = ["large_a", "large_b", "large_c", "mid_a", "mid_b", "mid_c", "small_a", "small_b",
             "tall_a", "tall_b", "tall_c", "tiny_a"]
TUFTS = ["mid_b", "mid_c", "small_a", "small_b", "tiny_a"]
CONFIG = {
    # base: ground texture set; clumps: tuft variants, per-tile count range, scale range;
    # dead: dry recolour amount; hsv: grass tint; stones: per-tile count range (0 = none).
    # Author feedback 2026-09-27: grass is sparse, small individual tufts with the base ground
    # showing through; stones few, large and warm.
    "oasis": dict(base="leafy_grass", block=456, tint=(0.8, 1.05, 0.6), tex_m=1.5, contrast=0.0, dome_k=0.6,
                  clumps=gm("grass_medium_01", TUFTS) + gm("grass_medium_02", TUFTS),
                  count=(8, 12), scale=(0.9, 1.3), dead=0.0, hsv=(0.52, 1.4, 3.0), squash=(0.6, 0.85), stones=0),
    "earth": dict(base="withered_grass", block=304, tint=(1.06, 0.98, 0.84), tex_m=1.0, contrast=0.45,
                  clumps=gm("grass_medium_01", TUFTS) + gm("grass_medium_02", TUFTS),
                  count=(4, 7), scale=(1.1, 1.5), dead=1.0, hsv=(0.5, 1.15, 2.8), squash=(0.6, 0.85), stones=0),
    "thick_scrub": dict(base="leafy_grass", block=1192, tint=(0.95, 0.97, 0.8), tex_m=1.5, contrast=0.1, dome_k=0.5,
                        clumps=gm("grass_medium_01", TUFTS) + gm("grass_medium_02", TUFTS),
                        count=(5, 8), scale=(0.9, 1.3), dead=0.25, hsv=(0.52, 1.3, 2.3), squash=(0.6, 0.85), stones=0),
    "scrub": dict(base="grass_path_2", block=760, tint=(1.04, 1.0, 0.9), tex_m=1.5, contrast=0.2, dome_k=0.25,
                  clumps=gm("grass_medium_01", TUFTS) + gm("grass_medium_02", TUFTS),
                  count=(2, 4), scale=(1.1, 1.5), dead=0.6, hsv=(0.5, 1.1, 2.0), squash=(0.6, 0.85), stones=0),
    "earth_stones": dict(base="withered_grass", block=152, tint=(1.06, 0.98, 0.84), tex_m=1.0, contrast=0.45,
                         clumps=gm("grass_medium_01", TUFTS) + gm("grass_medium_02", TUFTS),
                         count=(3, 5), scale=(1.1, 1.5), dead=1.0, hsv=(0.5, 1.15, 2.8), squash=(0.6, 0.85),
                         stones=(0, 1), stone_scale=(0.4, 0.6)),
}
CFG = CONFIG[TYPE]
if arg("--count"):
    CFG["count"] = tuple(int(x) for x in arg("--count").split(","))
BLOCK = CFG["block"]
SPECS = json.load(open(os.path.join(ROOT, "tools", "tile_land_macros_specs.json")))

# ---------------------------------------------------------------- layout
def piece_order(n):
    cells = [(r, c) for r in range(n) for c in range(n)]
    return sorted(cells, key=lambda rc: (rc[0] + rc[1], rc[0]))

def groups():
    """Yield (group_key, n, [(offset, r, c)], kind) for the whole block."""
    for o in range(36):
        yield ("s%d" % o, 1, [(o, 0, 0)], "single")
    for n, off in ((2, 36), (3, 52), (4, 88)):
        for p in range(4):
            yield ("m%d_%d" % (n, p), n, [(off + p * n * n + k, r, c) for k, (r, c) in enumerate(piece_order(n))], "macro")

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dev_type]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == dev_type
                sc.cycles.device = "GPU"
                break
        except Exception:
            pass
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 4
    sc.cycles.transparent_max_bounces = 24
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "16"
    sc.render.resolution_percentage = 100
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.62, 0.68, 0.78, 1.0)
    bg.inputs[1].default_value = float(arg("--sky", "1.4"))
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = float(arg("--sun", "0.9")); sun.angle = math.radians(4)
    so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so)
    # light from screen upper-left (the view looks toward -x,+y; screen left is -x,-y)
    so.rotation_euler = (math.radians(40), 0, math.radians(-72))
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.sensor_fit = "HORIZONTAL"
    cam.ortho_scale = 64.0 / PPU; cam.clip_start = 0.01; cam.clip_end = 200
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = (math.radians(90) - ELEV, 0, math.radians(45))
    return sc, co

def abs_images(libdir, before):
    for im in bpy.data.images:
        if im.name not in before and im.filepath.startswith("//"):
            im.filepath = os.path.normpath(os.path.join(libdir, im.filepath[2:].replace("\\", "/")))

def load_clumps(names):
    """Append LOD1 clump meshes; returns {(lib, variant): object}."""
    out = {}
    libs = sorted(set(l for l, _ in names))
    for lib in libs:
        path = os.path.join(A, lib + "_4k", lib + "_4k.blend")
        before = set(i.name for i in bpy.data.images)
        want = [lib + "_geonodes_%s_LOD1" % v for l, v in names if l == lib]
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n in want]
        abs_images(os.path.dirname(path), before)
        for ob in dst.objects:
            if ob is None:
                continue
            v = ob.name.split("_geonodes_")[1].replace("_LOD1", "")
            ob.location = (0, 0, 0)
            out[(lib, v)] = ob
    hue, sat, val = CFG["hsv"]
    for m in bpy.data.materials:
        if m.node_tree and m.name.startswith("grass_medium"):
            for g in [n for n in m.node_tree.nodes if n.type == "GROUP"]:
                g.inputs["Dead Amount"].default_value = CFG["dead"]
                g.inputs["Hue"].default_value = hue
                g.inputs["Saturation"].default_value = sat
                g.inputs["Value"].default_value = val
    return out

def load_stones():
    path = os.path.join(A, "stones", "stone_small_abc.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = ["stone_small_a_lod1", "stone_small_b_lod1", "stone_small_c_lod1"]
    out = []
    for ob in dst.objects:
        key = ob.name.split("_lod")[0]
        mat = bpy.data.materials.new(key); mat.use_nodes = True
        nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]
        alb = nt.nodes.new("ShaderNodeTexImage")
        alb.image = bpy.data.images.load(os.path.join(A, "stones", "textures", key + "_albedo.png"))
        warm = nt.nodes.new("ShaderNodeMix"); warm.data_type = "RGBA"; warm.blend_type = "MULTIPLY"
        warm.inputs["Factor"].default_value = 1.0; warm.inputs[7].default_value = (1.45, 1.3, 1.05, 1.0)
        nt.links.new(alb.outputs["Color"], warm.inputs[6])
        cream = nt.nodes.new("ShaderNodeMix"); cream.data_type = "RGBA"
        cream.inputs["Factor"].default_value = 0.85; cream.inputs[7].default_value = (0.42, 0.24, 0.09, 1.0)
        nt.links.new(warm.outputs[2], cream.inputs[6])
        nt.links.new(cream.outputs[2], bs.inputs["Base Color"])  # warm tan limestone (linear RGB)
        nim = nt.nodes.new("ShaderNodeTexImage")
        nim.image = bpy.data.images.load(os.path.join(A, "stones", "textures", key + "_normal.png"))
        nim.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(nim.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
        bs.inputs["Roughness"].default_value = 0.85
        ob.data.materials.clear(); ob.data.materials.append(mat)
        # bake to Z-up, base at origin, unit max size
        ob.data.transform(ob.matrix_basis); ob.matrix_basis = Matrix.Identity(4)
        bb = [Vector(c) for c in ob.bound_box]
        mn = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        mx = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        ctr = (mn + mx) / 2
        ob.data.transform(Matrix.Translation(Vector((-ctr.x, -ctr.y, -mn.z))))
        size = max(mx - mn)
        ob.data.transform(Matrix.Scale(1.0 / size, 4))
        out.append(ob)
    return out

def ground_material():
    base = CFG["base"]
    d = os.path.join(A, base + "_4k", "textures")
    mat = bpy.data.materials.new("ground"); mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    bs = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    # anti-tiling: two samplings of the same texture set (the second rotated and offset),
    # blended by a low-frequency noise mask, so a repeat is never visible inside a macro group
    mA = N.new("ShaderNodeMapping"); mA.inputs["Scale"].default_value = (1 / CFG["tex_m"],) * 3
    mB = N.new("ShaderNodeMapping"); mB.inputs["Scale"].default_value = (1 / CFG["tex_m"],) * 3
    mB.inputs["Rotation"].default_value = (0, 0, math.radians(37)); mB.inputs["Location"].default_value = (0.31, 0.57, 0)
    L.new(geo.outputs["Position"], mA.inputs["Vector"]); L.new(geo.outputs["Position"], mB.inputs["Vector"])
    mask_n = N.new("ShaderNodeTexNoise"); mask_n.inputs["Scale"].default_value = 0.9 / CFG["tex_m"]
    mask_n.inputs["Detail"].default_value = 2.0
    L.new(geo.outputs["Position"], mask_n.inputs["Vector"])
    mask = N.new("ShaderNodeMapRange"); mask.inputs[1].default_value = 0.42; mask.inputs[2].default_value = 0.58
    L.new(mask_n.outputs["Fac"], mask.inputs[0])
    def tex(fn, noncolor=False):
        outs = []
        img = bpy.data.images.load(os.path.join(d, fn))
        if noncolor: img.colorspace_settings.name = "Non-Color"
        for mp in (mA, mB):
            n = N.new("ShaderNodeTexImage"); n.image = img; n.interpolation = "Cubic"
            L.new(mp.outputs["Vector"], n.inputs["Vector"]); outs.append(n)
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(mask.outputs[0], mx.inputs["Factor"])
        L.new(outs[0].outputs["Color"], mx.inputs[6]); L.new(outs[1].outputs["Color"], mx.inputs[7])
        class O: pass
        o = O(); o.outputs = {"Color": mx.outputs[2]}; return o
    diff = tex("%s_diff_4k.jpg" % base)
    nor = tex("%s_nor_gl_4k.exr" % base, True)
    rough_fn = [f for f in os.listdir(d) if "_rough_" in f][0]
    rough = tex(rough_fn, True)
    # low-frequency brightness/hue drift so large areas do not look flat-printed
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 1.0
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    ramp = N.new("ShaderNodeMapRange"); ramp.inputs[1].default_value = 0.3; ramp.inputs[2].default_value = 0.7
    ramp.inputs[3].default_value = 0.88; ramp.inputs[4].default_value = 1.10
    L.new(noise.outputs["Fac"], ramp.inputs[0])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    comb = N.new("ShaderNodeCombineXYZ")
    for i in range(3): L.new(ramp.outputs[0], comb.inputs[i])
    bc = N.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = CFG.get("contrast", 0.0)
    L.new(diff.outputs["Color"], bc.inputs["Color"])
    L.new(bc.outputs["Color"], mul.inputs[6]); L.new(comb.outputs[0], mul.inputs[7])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs[7].default_value = (*CFG["tint"], 1.0)
    L.new(mul.outputs[2], tint.inputs[6])
    L.new(tint.outputs[2], bs.inputs["Base Color"])
    L.new(rough.outputs["Color"], bs.inputs["Roughness"])
    nm = N.new("ShaderNodeNormalMap"); L.new(nor.outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return mat

# ---------------------------------------------------------------- geometry
def bump(a, b, H):
    # rounded, flat-topped dome that meets the ground at the tile edges
    return H * (math.sin(math.pi * a) * math.sin(math.pi * b)) ** 0.6

def dome_top_px(H):
    """Highest image row (px above frame bottom) reached by a dome of height H metres."""
    best = 0.0
    for i in range(41):
        for j in range(41):
            a, b = i / 40, j / 40
            best = max(best, 16 - 16 * ((a - 0.5) + (b - 0.5)) + bump(a, b, H) * ZPX)
    return best

def solve_dome(target_px):
    lo, hi = 0.0, 2.0
    if dome_top_px(0) >= target_px:
        return 0.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if dome_top_px(mid) < target_px: lo = mid
        else: hi = mid
    return lo

def tile_world(gx, gy, r, c, a, b):
    """World XY of tile-local (a,b) in [0,1]: a along columns (+x), b along rows (-y)."""
    return Vector((gx + (c + a) * S, gy - (r + b) * S, 0))

def make_ground(name, gx, gy, r, c, H, mat, sub=20):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    verts = {}
    for i in range(sub + 1):
        for j in range(sub + 1):
            a, b = i / sub, j / sub
            p = tile_world(gx, gy, r, c, a, b); p.z = bump(a, b, H)
            verts[i, j] = bm.verts.new(p)
    for i in range(sub):
        for j in range(sub):
            bm.faces.new((verts[i, j], verts[i, j + 1], verts[i + 1, j + 1], verts[i + 1, j]))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
        f.smooth = True
    bm.to_mesh(me); bm.free()
    if H > 0:
        # shade the dome like flat ground so it reads as a raised tuft, not a lit hill
        me.normals_split_custom_set([(0.0, 0.0, 1.0)] * len(me.loops))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def frame_px(ob_corners, gx, gy, r, c):
    """Map world points to (x px from left, y px above bottom) in the tile's own frame."""
    out = []
    cx, cy = gx + (c + 0.5) * S, gy - (r + 0.5) * S
    for p in ob_corners:
        du = (p.x - cx) / S; dv = -(p.y - cy) / S
        out.append((32 + 32 * (du - dv), 16 - 16 * (du + dv) + p.z * ZPX))
    return out

def scatter(rng, gx, gy, r, c, H, h, protos, count, scale_rng, kind_scale=1.0, is_stone=False, squash=(1.0, 1.0)):
    obs = []
    for _ in range(count):
        proto = rng.choice(protos)
        s = rng.uniform(*scale_rng) * kind_scale
        # stones stay fully inside the tile: a stone crossing an edge shows its buried,
        # shadowed underside where the neighbour's ground is not drawn
        edge = (0.4 * s / S + 0.01) if is_stone else 0.0
        a, b = rng.uniform(edge, 1 - edge), rng.uniform(edge, 1 - edge)
        rot = rng.uniform(0, 2 * math.pi)
        sq = rng.uniform(*squash)
        base = tile_world(gx, gy, r, c, a, b); base.z = bump(a, b, H) - (0.01 if not is_stone else 0.25 * s)
        # fit inside the stock frame: grass is flattened a little where headroom is short and
        # otherwise clipped at the frame top (full flattening leaves pale spots at every apex);
        # stones shrink instead
        for _try in range(24):
            M = Matrix.Translation(base) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Diagonal((1, 1, sq, 1))
            corners = [M @ Vector(v) for v in proto.bound_box]
            px = frame_px(corners, gx, gy, r, c)
            top = max(y for _, y in px)
            if top <= h - 1.5:
                break
            if not is_stone:
                if sq > MIN_SQUASH: sq *= 0.85
                else: break
            else:
                s *= 0.85
        if is_stone and s < scale_rng[0] * kind_scale * 0.5:
            continue
        ob = bpy.data.objects.new("i", proto.data); ob.matrix_world = M
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    return obs

# ---------------------------------------------------------------- main
def main():
    sc, cam = reset()
    names = CFG["clumps"]
    clumps = load_clumps(names)
    protos = [clumps[k] for k in names if k in clumps]
    for p in protos:
        p.hide_render = True
        if p.name not in sc.collection.objects: sc.collection.objects.link(p)
    stones = load_stones() if CFG["stones"] else []
    for p in stones:
        p.hide_render = True
        if p.name not in sc.collection.objects: sc.collection.objects.link(p)
    gmat = ground_material()
    outdir = os.path.join(ROOT, "work", "renders", TYPE); os.makedirs(outdir, exist_ok=True)
    gi = 0
    for key, n, pieces, kind in groups():
        gi += 1
        sids = [BLOCK + 1 + o for o, _, _ in pieces]
        if ONLY and not (ONLY & set(sids)):
            continue
        rng = random.Random(zlib.crc32((TYPE + ":" + key).encode()))
        gx, gy = gi * 23.7 + rng.uniform(0, 5), gi * 11.3 + rng.uniform(0, 5)
        tiles = []
        for o, r, c in pieces:
            sid = BLOCK + 1 + o; h = SPECS[str(sid)]["h"]
            # Author, 2026-10-04: no raised shingle/dome treatment, no bent
            # tile planes. Native taller frame padding is available for grass
            # and stones; it is not a target height for the ground surface.
            H = 0.0
            g = make_ground("g%d" % sid, gx, gy, r, c, H, gmat)
            cnt = rng.randint(*CFG["count"])
            objs = scatter(rng, gx, gy, r, c, H, h, protos, cnt, CFG["scale"], squash=CFG["squash"])
            if CFG["stones"]:
                objs += scatter(rng, gx, gy, r, c, H, h, stones, rng.randint(*CFG["stones"]), CFG["stone_scale"], is_stone=True)
            print("TILE", sid, "h", h, "dome %.3f" % H, "placed", len(objs), "of", cnt, flush=True)
            tiles.append((sid, r, c, h, g, objs))
        allobs = [t[4] for t in tiles] + [o for t in tiles for o in t[5]]
        for sid, r, c, h, g, objs in tiles:
            if ONLY and sid not in ONLY:
                continue
            mine = set([g] + objs)
            for ob in allobs:
                ob.visible_camera = ob in mine
            sc.render.resolution_x = 64 * SS; sc.render.resolution_y = h * SS
            cam.data.ortho_scale = 64.0 / PPU
            centre = tile_world(gx, gy, r, c, 0.5, 0.5)
            R = cam.rotation_euler.to_matrix()
            up = R @ Vector((0, 1, 0)); back = R @ Vector((0, 0, 1))
            d = h / 2.0 - 16.0
            cam.location = centre + up * (d / PPU) + back * 50
            sc.render.filepath = os.path.join(outdir, "%d.png" % sid)
            bpy.ops.render.render(write_still=True)
            print("RENDERED", sid, flush=True)
        for ob in allobs:
            bpy.data.objects.remove(ob, do_unlink=True)

main()
