"""Three density previews: approved R5 Dirt PBR + existing Medium grass meshes.

Headless Blender -- --type earth --samples 64. Review only, not a tile export.
"""
from pathlib import Path
import hashlib, json, math, random
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/mediterranean_grass_r1'
OUT.mkdir(parents=True, exist_ok=True)
# Execute only R4's setup, then apply exactly the R5 lighting changes. Do not
# render into or change either preserved baseline folder.
reference = ROOT / 'tools/render_dirt_arid_r4.py'
code = reference.read_text().split("scene.render.filepath = str(OUT / 'arid_raw.png')", 1)[0]
changes = {
    "'work/dirt_arid_r4'": "'work/mediterranean_grass_r1'",
    'energy = 2.6': 'energy = 5.0',
    '(.78, .77, .72, 1)': '(.84, .82, .75, 1)',
    'default_value = 1.45': 'default_value = 1.65',
}
for old, new in changes.items():
    assert code.count(old) == 1, (old, code.count(old))
    code = code.replace(old, new)
setup = {'__file__': str(reference), '__name__': 'soil_setup'}
exec(compile(code, str(reference), 'exec'), setup)
scene, camera, ground = (setup[key] for key in ('scene', 'camera', 'ground'))
base_api = setup['scope']['scope']
assert len(ground.data.vertices) == 4 and all(v.co.z == 0 for v in ground.data.vertices)

# Same Diamond Sharpen finish as the author's approved R5 dirt.
if hasattr(scene, 'compositing_node_group'):
    tree = bpy.data.node_groups.new('Shared soil and grass light sharpen', 'CompositorNodeTree')
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    output = tree.nodes.new('NodeGroupOutput')
else:
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    output = tree.nodes.new('CompositorNodeComposite')
layer = tree.nodes.new('CompositorNodeRLayers')
sharp = tree.nodes.new('CompositorNodeFilter')
if sharp.inputs.get('Type'):
    sharp.inputs['Type'].default_value = 'Diamond Sharpen'
else:
    sharp.filter_type = 'SHARPEN'
sharp.inputs['Factor'].default_value = .10
tree.links.new(layer.outputs['Image'], sharp.inputs['Image'])
tree.links.new(sharp.outputs['Image'], output.inputs['Image'])

protos, inputs, groups = [], [Path(__file__), reference,
    ROOT / 'tools/render_dirt_pbr_r3.py', ROOT / 'tools/render_dirt_sunny_r5.py',
    ROOT / 'tools/render_ground.py', ROOT / 'tools/preview_grass_additions_r5.py',
    ROOT / 'tools/preview_grass_additions_r6.py'], {}
for lib, names in (
    ('grass_medium_01', ('grass_medium_01_geonodes_mid_c_LOD1', 'grass_medium_01_geonodes_small_b_LOD1')),
    ('grass_medium_02', ('grass_medium_02_a', 'grass_medium_02_b')),
):
    path = ROOT / f'assets_src/{lib}_4k/{lib}_4k.blend'
    before = set(i.name for i in bpy.data.images)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        assert all(name in src.objects for name in names)
        dst.objects = list(names)
    base_api['abs_images'](str(path.parent), before)
    inputs += [path, *sorted((path.parent / 'textures').glob('*'))]
    protos += dst.objects

visited_trees = set()
palette = [(0., (34, 57, 12)), (.12, (68, 108, 24)),
           (.40, (110, 151, 43)), (.80, (156, 178, 72))]
def linear(value):
    value /= 255.
    return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
def visit(tree):
    if tree.as_pointer() in visited_trees:
        return
    visited_trees.add(tree.as_pointer())
    for node in list(tree.nodes):
        if node.type == 'GROUP' and node.node_tree:
            original = node.node_tree
            if original.name not in groups:
                groups[original.name] = original.copy()
            node.node_tree = groups[original.name]
            for key, value in (('Dead Amount', 0.), ('Hue', .5), ('Saturation', 1.10), ('Value', 1.0)):
                if node.inputs.get(key):
                    node.inputs[key].default_value = value
            visit(node.node_tree)
        if node.type not in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE', 'BSDF_TRANSLUCENT'):
            continue
        colour = node.inputs.get('Base Color') or node.inputs.get('Color')
        if colour and colour.is_linked:
            source = colour.links[0].from_socket
            luminance = tree.nodes.new('ShaderNodeRGBToBW')
            ramp = tree.nodes.new('ShaderNodeValToRGB')
            ramp.name = 'Shared warm green from original blade texture luminance'
            ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
            for index, (position, rgb) in enumerate(palette):
                stop = ramp.color_ramp.elements[0] if index == 0 else ramp.color_ramp.elements.new(position)
                stop.position = position
                stop.color = tuple(linear(value) for value in rgb) + (1.,)
            tree.links.new(source, luminance.inputs[0])
            tree.links.new(luminance.outputs[0], ramp.inputs[0])
            tree.links.new(ramp.outputs['Color'], colour)

meshes, materials = [], {}
for proto in protos:
    mesh = proto.data.copy()
    mesh.materials.clear()
    for original in proto.data.materials:
        if original.name not in materials:
            material = original.copy()
            visit(material.node_tree)
            materials[original.name] = material
        mesh.materials.append(materials[original.name])
    meshes.append(mesh)

# Continuous 16x16 periodic best-candidate distribution; no per-tile insets.
# Spatial buckets bound the distance search at high density. Prefixes are the
# same field: increasing density adds plants without moving existing ones.
rand = random.Random(90270)
points, buckets = [], {}
period, cell = 16., .5
def nearest(a, b):
    ix, iy = int(a / cell), int(b / cell)
    neighbours = [index for dx in range(-2, 3) for dy in range(-2, 3)
                  for index in buckets.get(((ix + dx) % 32, (iy + dy) % 32), [])]
    return min((min(abs(a - points[i][0]), period - abs(a - points[i][0])) ** 2
              + min(abs(b - points[i][1]), period - abs(b - points[i][1])) ** 2
                for i in neighbours), default=2.)
for index in range(12 * 256):
    candidates = [(rand.uniform(0, period), rand.uniform(0, period)) for _ in range(32)]
    a, b = max(candidates, key=lambda p: nearest(*p))
    points.append((a, b))
    buckets.setdefault((int(a / cell), int(b / cell)), []).append(index)

objects, placements = [], []
for index, (a, b) in enumerate(points):
    proto = protos[index % 4]
    bb = [Vector(p) for p in proto.bound_box]
    native_h = max(p.z for p in bb) - min(p.z for p in bb)
    rng = random.Random(87000 + index)
    # Exact existing R5/R6 height recipe, including its vertical multiplier.
    height = .14 if index % 4 == 1 else .27
    scale = min(2.40, height / native_h) * rng.uniform(.97, 1.03)
    local = (Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((1., 1., 2., 1.)) @ Matrix.Scale(scale, 4)
             @ Matrix.Translation(Vector((0, 0, -min(p.z for p in bb)))))
    root = Vector((a - 4, 4 - b, .001))
    obj = bpy.data.objects.new(f'grass_root_{index:04d}', meshes[index % 4])
    scene.collection.objects.link(obj)
    obj.matrix_world = Matrix.Translation(root) @ local
    objects.append(obj)
    placements.append({'index': index, 'source': proto.name, 'root': list(root),
                       'height_native_px': 2 * native_h * scale * base_api['ZPX']})

families = [('scrub', 'Sparse', 3), ('thick_scrub', 'Medium', 6), ('oasis', 'Thick', 12)]
for key, label, count in families:
    for i, obj in enumerate(objects):
        obj.hide_render = i >= count * 256
    scene.render.filepath = str(OUT / f'{key}_render.png')
    bpy.ops.render.render(write_still=True)
    # Separate silhouettes are evidence for coverage, not sprite recolouring.
    ground.hide_render = True
    scene.render.filepath = str(OUT / f'{key}_grass.png')
    bpy.ops.render.render(write_still=True)
    ground.hide_render = False
    print('GRASS_DENSITY_COMPLETE', key, flush=True)

for obj in objects:
    obj.hide_render = True
scene.render.filepath = str(OUT / 'soil_control.png')
bpy.ops.render.render(write_still=True)
inputs += [ROOT / 'assets_src/dirt_4k/dirt_4k.blend',
           *sorted((ROOT / 'assets_src/dirt_4k/textures').glob('*'))]
manifest = {
    'state': 'PROPOSED', 'installed': False, 'native_tile_export': False,
    'soil_baseline': '1a2881d; author Excellent, 2026-10-06',
    'soil_settings_identical_to_r5': True, 'flat_ground_z': 0,
    'camera': {'elevation': 30, 'azimuth': 45, 'resolution': [2048, 1024], 'native': [512, 256]},
    'lighting': {'sun': 5., 'sky': 1.65, 'sky_rgb': [.84, .82, .75]},
    'grass_size_baseline': 'grass_additions_r6 d22e577; identical source names and height recipe',
    'grass_material': {'source': 'original Medium 01/02 PBR textures, not native game pixels',
                       'dead_amount': 0, 'hue': .5, 'saturation': 1.10,
                       'value': 1., 'luminance_palette_srgb': palette,
                       'preserved': 'source texture luminance, alpha, normal and roughness'},
    'scatter': {'seed': 90270, 'period_metres': 16, 'best_candidates': 32,
                'tile_inset': False, 'prefix_density': True},
    'families': {key: {'label': label, 'clumps_per_tile_average': count,
                       'field_root_count': count * 256} for key, label, count in families},
    'placements': placements,
    'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('MEDITERRANEAN_GRASS_R1_COMPLETE', flush=True)
