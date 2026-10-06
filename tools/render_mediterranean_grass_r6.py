"""R6: softer lighter plants and a sparse dry-brown clump variant.

Consolidated checked edits to frozen R1, retaining R4 size/soil/scatter.
"""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r1.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ("'work/mediterranean_grass_r1'", "'work/mediterranean_grass_r6'", 2),
    ('(34, 57, 12)', '(77, 102, 17)', 1),
    ('(68, 108, 24)', '(140, 174, 36)', 1),
    ('(110, 151, 43)', '(184, 214, 65)', 1),
    ('(156, 178, 72)', '(214, 230, 99)', 1),
    ('period, cell = 16., .5', 'period, cell = 16., .125', 1),
    ('range(-2, 3)', 'range(-3, 4)', 2), ('% 32', '% 128', 2),
    ('range(12 * 256)', 'range(37 * 256)', 1),
    ('scale = min(2.40, height / native_h) * rng.uniform(.97, 1.03)',
     'scale = 1.30 * min(2.40, height / native_h) * rng.uniform(.97, 1.03)', 1),
    ("families = [('scrub', 'Sparse', 3), ('thick_scrub', 'Medium', 6), ('oasis', 'Thick', 12)]",
     "families = [('earth', 'Almost bare', .15), ('scrub', 'Thin', 5.75), ('thick_scrub', 'Medium', 14.5), ('oasis', 'Thick', 37)]", 1),
    ('obj.hide_render = i >= count * 256',
     "obj.hide_render = (i >= int(count * 256)) or (key == 'earth' and i % 4 != 1)", 1),
    ("'field_root_count': count * 256", "'field_root_count': int(count * 256)", 1),
    ('obj.matrix_world = Matrix.Translation(root) @ local',
     "obj.color = (1. if random.Random(164000 + index).random() < .08 else 0., 1., 1., 1.)\n    obj.matrix_world = Matrix.Translation(root) @ local", 1),
    ('MEDITERRANEAN_GRASS_R1_COMPLETE', 'MEDITERRANEAN_GRASS_R6_COMPLETE', 1),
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
        for i, (position, rgb) in enumerate(((0., (60, 48, 25)), (.12, (102, 86, 44)),
                                           (.40, (151, 133, 76)), (.80, (186, 168, 110)))):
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
scope = {'__file__': str(reference), '__name__': 'r6_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r6'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r5'] = {
    'coverage_targets': {'earth': 'almost none', 'scrub': .30, 'thick_scrub': .60, 'oasis': .90},
    'base_palette': 'R4 colours positively reviewed by author; unchanged ramp',
    'per_clump_variation': {'source': 'Object Info Random on copied 3D shaders',
                           'linear_hsv_value': [.85, 1.15], 'hue': [.498, .502], 'saturation': [1.02, .98]},
    'lighter_saturation': {'random_threshold': .5, 'multiplier_at_threshold': 1., 'multiplier_at_lightest': .80, 'clamp': True},
    'retained': 'R5 value/hue/base palette, darker saturation, family counts/size/placement, source maps, soil, camera, light, compositor sharpen',
}
manifest['dry_clumps'] = {'probability': .08, 'seed_offset': 164000,
                         'independent_of_brightness_and_scatter': True,
                         'palette_srgb': [[60,48,25], [102,86,44], [151,133,76], [186,168,110]],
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
print('R6_MANIFEST_COMPLETE', flush=True)
