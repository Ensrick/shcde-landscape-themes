"""R5:30/60/90 coverage and subtle per-object variation on R4 grass colours.

Consolidated checked edits to frozen R1, retaining R4 size/soil/scatter.
"""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r1.py'
code = reference.read_text(encoding='utf-8')
changes = [
    ("'work/mediterranean_grass_r1'", "'work/mediterranean_grass_r5'", 2),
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
    ('MEDITERRANEAN_GRASS_R1_COMPLETE', 'MEDITERRANEAN_GRASS_R5_COMPLETE', 1),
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
        for target in targets:
            tree.links.new(hsv.outputs['Color'], target)
for material in materials.values():
    vary_grass(material.node_tree)

'''
anchor = '# Continuous 16x16 periodic best-candidate distribution; no per-tile insets.'
assert code.count(anchor) == 1
code = code.replace(anchor, variation + anchor)
scope = {'__file__': str(reference), '__name__': 'r5_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r5'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r4'] = {
    'coverage_targets': {'earth': 'almost none', 'scrub': .30, 'thick_scrub': .60, 'oasis': .90},
    'base_palette': 'R4 colours positively reviewed by author; unchanged ramp',
    'per_clump_variation': {'source': 'Object Info Random on copied 3D shaders',
                           'linear_hsv_value': [.85, 1.15], 'hue': [.498, .502], 'saturation': [1.02, .98]},
    'retained': 'R4 size, source maps, placement sequence, Earth tufts, soil, camera, light, compositor sharpen',
}
manifest['families']['earth']['field_visible_root_count'] = 10
manifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R5_MANIFEST_COMPLETE', flush=True)
