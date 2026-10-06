"""Bare Dirt review: anti-tiling material, then independent native patches.

Headless Blender: -P tools/render_dirt_earth_r2.py -- --type earth --samples 32
Pass --proof-only to render the continuous material before the tile export.
Source photograph and the installed theme are never changed.
"""
from pathlib import Path
import hashlib, json, math, sys
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_earth_r2'
OUT.mkdir(parents=True, exist_ok=True)
ref = ROOT / 'tools/render_ground.py'
scope = {'__file__': str(ref), '__name__': 'dirt_reference'}
exec(compile(ref.read_text().rsplit('\nmain()', 1)[0], str(ref), 'exec'), scope)
sc, cam = scope['reset']()
sc.render.image_settings.color_depth = '8'
source = ROOT / 'assets_src/dirt_4k/dirt_4k.blend'
before = set(i.name for i in bpy.data.images)
with bpy.data.libraries.load(str(source), link=False) as (src, dst):
    dst.materials = list(src.materials)
scope['abs_images'](str(source.parent), before)
original = next(m for m in dst.materials if m and m.use_nodes and any(
    n.type == 'TEX_IMAGE' and n.image and 'dirt_diff' in n.image.name
    for n in m.node_tree.nodes))
images = {k: next(n.image for n in original.node_tree.nodes
                 if n.type == 'TEX_IMAGE' and n.image and k in n.image.name)
          for k in ('dirt_diff', 'dirt_nor', 'dirt_rough')}

# Condition the MATERIAL's albedo, not the finished tile images. Remove broad
# photographic light/colour patches before stochastic sampling; otherwise
# independently selected native pieces can still look like brown squares.
# Keep source files untouched; the hashed recipe reproduces the derived input.
src_diff = images['dirt_diff']
w, h = src_diff.size
pixels = np.empty(w * h * 4, dtype=np.float32)
src_diff.pixels.foreach_get(pixels)
pixels = pixels.reshape(h, w, 4)
fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
gaussian = np.exp(-2 * math.pi ** 2 * 180 ** 2 * (fx * fx + fy * fy))
encoded = pixels[:, :, :3]
# Blender byte-image pixels expose encoded sRGB values; new float images are
# scene-linear. Explicit conversion prevents the derived albedo becoming pale.
rgb = np.where(encoded <= .04045, encoded / 12.92, ((encoded + .055) / 1.055) ** 2.4)
low = np.stack([np.fft.irfft2(np.fft.rfft2(rgb[:, :, k]) * gaussian, s=(h, w)) for k in range(3)], axis=2)
mean = rgb.mean(axis=(0, 1))
derived = np.ones_like(pixels)
derived[:, :, :3] = np.clip(mean + (rgb - low) * 1.35, 0, 1)
diff = bpy.data.images.new('Dirt photographed grain - broad patches removed', width=w, height=h, float_buffer=True)
diff.colorspace_settings.name = 'Linear Rec.709'
diff.pixels.foreach_set(derived.reshape(-1)); diff.pack()
images['dirt_diff'] = diff


def material(period, seed=0):
    """Mix aligned PBR samples; no one-metre photograph reset.

    Native groups use different sample offsets, but the same soil colour
    distribution and texture density. No edge-band, per-tile rim or shade.
    """
    mat = bpy.data.materials.new('Dirt anti-repeat')
    mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    def node(t): return N.new(t)
    def mathnode(op, a, b=None):
        n = node('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def vecnode(op, a, b):
        n = node('ShaderNodeVectorMath'); n.operation = op
        L.new(a, n.inputs[0]); n.inputs[1].default_value = b
        return n.outputs['Vector']
    def blend(a, b, f):
        n = node('ShaderNodeMixRGB')
        if isinstance(f, (float, int)): n.inputs[0].default_value = f
        else: L.new(f, n.inputs[0])
        L.new(a, n.inputs[1]); L.new(b, n.inputs[2])
        return n.outputs[0]
    geo = node('ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    sample_coords = []
    angles = (0, 37, -53)
    for i, (angle, factor) in enumerate(zip(angles, (1., 1.157, .883))):
        mp = node('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / (period * factor),) * 3
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(angle))
        mp.inputs['Location'].default_value = (.173 + i * .413 + seed * .371,
                                                .287 + i * .271 + seed * .619, 0)
        L.new(pos, mp.inputs['Vector']); sample_coords.append(mp.outputs['Vector'])
    noise = node('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = .8
    noise.inputs['Detail'].default_value = 2
    L.new(vecnode('ADD', pos, (seed * 7.31, seed * 3.73, 0)), noise.inputs['Vector'])
    # Soft mixing rather than hard patches; preserve small photographed grain.
    fac = mathnode('ADD', mathnode('MULTIPLY', noise.outputs['Fac'], .6), .2)
    def sample(img, coords):
        t = node('ShaderNodeTexImage'); t.image = img
        t.interpolation = 'Cubic'; L.new(coords, t.inputs['Vector'])
        return t.outputs['Color']
    channels = {}
    for key, img in images.items():
        cols = []
        for angle, coords in zip(angles, sample_coords):
            color = sample(img, coords)
            if key == 'dirt_nor':
                # Rotating UVs also rotates tangent normals. Convert to world
                # vectors and rotate back before mixing, rather than lighting
                # all rotated photographs as though their axes were unchanged.
                v = vecnode('SUBTRACT', color, (.5, .5, .5))
                rot = node('ShaderNodeVectorRotate'); rot.rotation_type = 'AXIS_ANGLE'
                rot.inputs['Axis'].default_value = (0, 0, 1)
                rot.inputs['Angle'].default_value = -math.radians(angle)
                L.new(v, rot.inputs['Vector'])
                color = vecnode('ADD', rot.outputs[0], (.5, .5, .5))
            cols.append(color)
        result = blend(blend(cols[0], cols[1], fac), cols[2], .3)
        channels[key] = result
    bs = node('ShaderNodeBsdfPrincipled')
    L.new(channels['dirt_diff'], bs.inputs['Base Color'])
    L.new(channels['dirt_rough'], bs.inputs['Roughness'])
    nm = node('ShaderNodeNormalMap'); nm.space = 'WORLD'
    nm.inputs['Strength'].default_value = .3
    L.new(channels['dirt_nor'], nm.inputs['Color']); L.new(nm.outputs[0], bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = .18
    out = node('ShaderNodeOutputMaterial'); L.new(bs.outputs[0], out.inputs['Surface'])
    return mat


def render(name, size, mat):
    # Overscan plane supplies opaque soil behind every crop, so downsampling
    # cannot blend transparent black into native diamond edge colours.
    ob = scope['make_ground'](name, -1, 1, 0, 0, 0, mat, sub=1)
    for v in ob.data.vertices:
        v.co.x = -1 + (v.co.x + 1) * (size + 2)
        v.co.y = 1 + (v.co.y - 1) * (size + 2)
    sc.render.resolution_x = size * 64 * 4
    sc.render.resolution_y = size * 32 * 4
    cam.data.ortho_scale = size * 64 / scope['PPU']
    back = cam.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    cam.location = Vector((size / 2, -size / 2, 0)) + back * 50
    path = OUT / 'raw' / (name + '.png'); path.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(path); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob, do_unlink=True)


bpy.data.lights['sun'].energy = 1.8
bg = sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.78, .75, .68, 1.)
bg.inputs[1].default_value = 1.65
for period in (1.2, 2.4):
    render('continuous_' + str(period).replace('.', '_'), 16, material(period))
if '--proof-only' not in sys.argv:
    records = []
    for gi, (key, n, pieces, kind) in enumerate(scope['groups']()):
        render(key, n, material(2.4, gi + 1))
        records.append({'key': key, 'size': n, 'pieces': pieces, 'seed': gi + 1})
    inputs = [source, Path(__file__), ref] + list((source.parent / 'textures').glob('*'))
    (OUT / 'render_manifest.json').write_text(json.dumps({
        'state': 'PROPOSED', 'installed': False, 'material_source': original.name,
        'texture_period_metres': 2.4, 'sample_rotations_degrees': [0, 37, -53],
        'sample_scale_ratios': [1, 1.157, .883], 'groups': records,
        'grass_objects': 0, 'geometry_z': 0, 'displacement': False,
        'normal_strength': .3, 'sun_energy': 1.8, 'sky_strength': 1.65,
        'sky_rgb': [.78, .75, .68], 'elevation_degrees': 30, 'orientation_degrees': 45,
        'samples': sc.cycles.samples, 'supersampling': 4,
        'albedo_conditioning': {'wrap_gaussian_sigma_source_px': 180, 'grain_gain': 1.35,
                                'source_decode': 'sRGB to scene-linear',
                                'derived_float_sha256': hashlib.sha256(derived.tobytes()).hexdigest(),
                                'linear_mean': mean.tolist(), 'tile_edge_band': False},
        'inputs': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    }, indent=2) + '\n')
print('DIRT_R2_COMPLETE', flush=True)
