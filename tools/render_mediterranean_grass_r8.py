"""R8: halve R7 plant size and recalibrate30/60/90 coverage.

Consolidated checked edits to frozen R1; retain R7 plant colours and soil.
"""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r1.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ("'work/mediterranean_grass_r1'", "'work/mediterranean_grass_r8'", 2),
    ('(34, 57, 12)', '(77, 102, 17)', 1),
    ('(68, 108, 24)', '(140, 174, 36)', 1),
    ('(110, 151, 43)', '(184, 214, 65)', 1),
    ('(156, 178, 72)', '(214, 230, 99)', 1),
    ('period, cell = 16., .5', 'period, cell = 16., .125', 1),
    ('range(-2, 3)', 'range(-3, 4)', 2), ('% 32', '% 128', 2),
    ('range(12 * 256)', 'range(240 * 256)', 1),
    ('scale = min(2.40, height / native_h) * rng.uniform(.97, 1.03)',
     'scale = .50 * .85 * 1.30 * min(2.40, height / native_h) * rng.uniform(.97, 1.03)', 1),
    ("families = [('scrub', 'Sparse', 3), ('thick_scrub', 'Medium', 6), ('oasis', 'Thick', 12)]",
     "families = [('earth', 'Almost bare', .15), ('scrub', 'Thin', 32), ('thick_scrub', 'Medium', 81.828125), ('oasis', 'Thick', 204)]", 1),
    ('obj.hide_render = i >= count * 256',
     "obj.hide_render = (i >= int(count * 256)) or (key == 'earth' and i % 4 != 1)", 1),
    ("'field_root_count': count * 256", "'field_root_count': int(count * 256)", 1),
    ('obj.matrix_world = Matrix.Translation(root) @ local',
     "obj.color = (1. if random.Random(164000 + index).random() < .08 else 0., 1., 1., 1.)\n    obj.matrix_world = Matrix.Translation(root) @ local", 1),
    ('MEDITERRANEAN_GRASS_R1_COMPLETE', 'MEDITERRANEAN_GRASS_R8_COMPLETE', 1),
]
for old, new, count in changes:
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)
variation = '''
# Variation follows individual 3D plants, never whole tiles or sprite masks.
variation_trees = set()
def vary_grass(tree):
    if tree.as_pointer() in variation_trees:
        return
    variation_trees.add(tree.as_pointer())
    for node in list(tree.nodes):
        if node.type == 'GROUP' and node.node_tree:
            vary_grass(node.node_tree)
        if not node.name.startswith('Shared warm green from original blade texture luminance'):
            continue
        targets = [link.to_socket for link in list(node.outputs['Color'].links)]
        info = tree.nodes.new('ShaderNodeObjectInfo')
        info.name = 'Stable random tone per grass clump'
        hsv = tree.nodes.new('ShaderNodeHueSaturation')
        hsv.name = 'Subtle lighter darker clumps around approved R4 palette'
        tree.links.new(node.outputs['Color'], hsv.inputs['Color'])
        for socket, low, high in (('Value', .85, 1.15), ('Hue', .498, .502), ('Saturation', 1.02, .98)):
            remap = tree.nodes.new('ShaderNodeMapRange')
            remap.inputs['To Min'].default_value = low
            remap.inputs['To Max'].default_value = high
            tree.links.new(info.outputs['Random'], remap.inputs['Value'])
            tree.links.new(remap.outputs[0], hsv.inputs[socket])
        # Preserve R5 saturation on the darker half; fade brighter plants only.
        sat_original = hsv.inputs['Saturation'].links[0].from_socket
        fade = tree.nodes.new('ShaderNodeMapRange')
        fade.name = 'Lighter clumps saturation multiplier only'
        fade.inputs['From Min'].default_value = .5
        fade.inputs['From Max'].default_value = 1.
        fade.inputs['To Min'].default_value = 1.
        fade.inputs['To Max'].default_value = .80
        fade.clamp = True
        tree.links.new(info.outputs['Random'], fade.inputs['Value'])
        multiply = tree.nodes.new('ShaderNodeMath')
        multiply.operation = 'MULTIPLY'
        tree.links.new(sat_original, multiply.inputs[0])
        tree.links.new(fade.outputs[0], multiply.inputs[1])
        tree.links.new(multiply.outputs[0], hsv.inputs['Saturation'])
        # Independently seeded object colour marks a sparse dry/dead variant.
        dry = tree.nodes.new('ShaderNodeValToRGB')
        dry.name = 'Dry brown plants retain original blade texture luminance'
        dry.color_ramp.elements.remove(dry.color_ramp.elements[1])
        for i, (position, rgb) in enumerate(((0., (92, 78, 44)), (.12, (140, 121, 72)),
                                           (.40, (182, 164, 108)), (.80, (213, 196, 143)))):
            stop = dry.color_ramp.elements[0] if i == 0 else dry.color_ramp.elements.new(position)
            stop.position = position
            stop.color = tuple(linear(value) for value in rgb) + (1.,)
        tree.links.new(node.inputs['Fac'].links[0].from_socket, dry.inputs['Fac'])
        selector = tree.nodes.new('ShaderNodeSeparateColor')
        tree.links.new(info.outputs['Color'], selector.inputs['Color'])
        blend = tree.nodes.new('ShaderNodeMixRGB')
        blend.blend_type = 'MIX'
        blend.name = 'Green or dry brown by individual clump'
        tree.links.new(selector.outputs['Red'], blend.inputs[0])
        tree.links.new(hsv.outputs['Color'], blend.inputs[1])
        tree.links.new(dry.outputs['Color'], blend.inputs[2])
        for target in targets:
            tree.links.new(blend.outputs[0], target)
for material in materials.values():
    vary_grass(material.node_tree)

'''
anchor = '# Continuous 16x16 periodic best-candidate distribution; no per-tile insets.'
assert code.count(anchor) == 1
code = code.replace(anchor, variation + anchor)

# Read the deterministic larger field prepared outside Blender.
start = code.index('rand = random.Random(90270)')
end = code.index('objects, placements = [], []', start)
scatter_setup = """cache_path = ROOT / 'work/mediterranean_grass_r8/scatter.json'
cache = json.loads(cache_path.read_text())
baseline_path = ROOT / 'work/mediterranean_grass_r7/manifest.json'
helper_path = ROOT / 'tools/scatter_mediterranean_grass_r8.py'
assert cache['baseline_sha256'] == hashlib.sha256(baseline_path.read_bytes()).hexdigest()
assert cache['helper_sha256'] == hashlib.sha256(helper_path.read_bytes()).hexdigest()
assert cache['root_count'] == 240 * 256
points = cache['points']
inputs += [cache_path, baseline_path, helper_path]

"""
code = code[:start] + scatter_setup + code[end:]
code = code.replace('objects, placements = [], []', 'objects, placements = [], []\nfield_collections, visibility_overrides = [], []')
link = '    scene.collection.objects.link(obj)'
assert code.count(link) == 1
code = code.replace(link, """    if index % 128 == 0:
        collection = bpy.data.collections.new(f'Grass visibility block {index // 128:04d}')
        collection.hide_render = True
        scene.collection.children.link(collection)
        field_collections.append(collection)
    field_collections[-1].objects.link(obj)""")

# Calibrate silhouette coverage after the requested uniform size reduction.
loop_start = code.index('for key, label, count in families:')
loop_end = code.index('for obj in objects:\n    obj.hide_render = True', loop_start)
replacement = """import numpy as np
def set_grass_visible(count, key):
    global visibility_overrides
    for obj in visibility_overrides:
        obj.hide_render = False
    visibility_overrides = []
    active_blocks = (count + 127) // 128
    for index, collection in enumerate(field_collections):
        hidden = index >= active_blocks
        if collection.hide_render != hidden:
            collection.hide_render = hidden
    if count:
        for i in range((active_blocks - 1) * 128, active_blocks * 128):
            if i >= count or (key == 'earth' and i % 4 != 1):
                objects[i].hide_render = True
                visibility_overrides.append(objects[i])
calibration_results = {}
for family_index, (key, label, density) in enumerate(families):
    count = int(density * 256)
    target = {'scrub': .30, 'thick_scrub': .60, 'oasis': .90}.get(key)
    trials = []
    for attempt in range(5):
        set_grass_visible(count, key)
        ground.hide_render = True
        layer_path = OUT / f'{key}_grass.png'
        scene.render.filepath = str(layer_path)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(layer_path), check_existing=False)
        pixels = np.empty(len(image.pixels), dtype=np.float32)
        image.pixels.foreach_get(pixels)
        cover = float(pixels.reshape(-1, 4)[:, 3].mean())
        bpy.data.images.remove(image)
        trials.append({'root_count': count, 'projected_alpha_cover': cover})
        print('COVER_TRIAL', key, count, cover, flush=True)
        if target is None or abs(cover - target) <= .005:
            break
        estimate = round(count * math.log(1 - target) / math.log(1 - cover))
        next_count = max(1, min(len(objects), estimate))
        assert next_count != count, ('Coverage cannot converge within available field', key, trials)
        count = next_count
    else:
        raise AssertionError(('Coverage calibration failed', key, trials))
    ground.hide_render = False
    families[family_index] = (key, label, count / 256.)
    calibration_results[key] = trials
    scene.render.filepath = str(OUT / f'{key}_render.png')
    bpy.ops.render.render(write_still=True)
    print('GRASS_DENSITY_COMPLETE', key, flush=True)

"""
code = code[:loop_start] + replacement + code[loop_end:]
assert code.count('for obj in objects:\n    obj.hide_render = True') == 1
code = code.replace('for obj in objects:\n    obj.hide_render = True', "set_grass_visible(0, 'soil')")

scope = {'__file__': str(reference), '__name__': 'r8_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r8'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r7'] = {
    'coverage_targets': {'earth': 'almost none', 'scrub': .30, 'thick_scrub': .60, 'oasis': .90},
    'base_palette': 'R4 colours positively reviewed by author; unchanged ramp',
    'per_clump_variation': {'source': 'Object Info Random on copied 3D shaders',
                           'linear_hsv_value': [.85, 1.15], 'hue': [.498, .502], 'saturation': [1.02, .98]},
    'lighter_saturation': {'random_threshold': .5, 'multiplier_at_threshold': 1., 'multiplier_at_lightest': .80, 'clamp': True},
    'retained': 'all R7 green/dry shaders, root prefix and per-index dry selection, source maps, soil, camera, light, compositor sharpen',
    'changes': 'uniform0.50 scale from R7; counts calibrated from isolated alpha; no material changes; grouped visibility',
}
manifest['grass_size_baseline'] = 'R7 scale multiplied uniformly by0.50; half-size blades and clumps'
manifest['size_multiplier_from_r7'] = .50
manifest['scatter_append_search'] = {'preserved_r7_prefix_roots': 15360, 'fine_cell_metres': .0625, 'period_metres': 16, 'seed': 90270}
manifest['coverage_calibration'] = scope['calibration_results']
manifest['visibility_blocks'] = {'block_size': 128, 'collection_count': len(scope['field_collections']), 'tail_overrides_only': True}
manifest['scatter_append_search']['distance_math'] = 'vectorized periodic distances in helper; preserved R7 root prefix'
manifest['dry_clumps'] = {'probability': .08, 'seed_offset': 164000,
                         'independent_of_brightness_and_scatter': True,
                         'palette_srgb': [[92,78,44], [140,121,72], [182,164,108], [213,196,143]],
                         'counts': {}}
for key, family in manifest['families'].items():
    plants = manifest['placements'][:family['field_root_count']]
    if key == 'earth':
        plants = [p for p in plants if p['index'] % 4 == 1]
    dead = [p for p in plants if scope['random'].Random(164000 + p['index']).random() < .08]
    manifest['dry_clumps']['counts'][key] = {'visible_roots': len(plants), 'dry_roots': len(dead),
                                           'root_fraction': len(dead) / len(plants),
                                           'by_source': {name: sum(p['source'] == name for p in dead)
                                                         for name in sorted({p['source'] for p in plants})}}
manifest['families']['earth']['field_visible_root_count'] = 10
manifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R8_MANIFEST_COMPLETE', flush=True)
