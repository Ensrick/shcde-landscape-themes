"""Slightly sharpen and dry the R3 4m source PBR material, headless only."""
from pathlib import Path
import hashlib, json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_arid_r4'; OUT.mkdir(parents=True, exist_ok=True)
reference = ROOT / 'tools/render_dirt_pbr_r3.py'
scope = {'__file__': str(reference), '__name__': 'arid_reference'}
exec(compile(reference.read_text().rsplit("\nbpy.data.lights['sun'].energy", 1)[0], str(reference), 'exec'), scope)
scene, camera = scope['scene'], scope['camera']
mat = scope['pbr_material'](4., False)
nt = mat.node_tree; shader = nt.nodes['Principled BSDF']
base = shader.inputs['Base Color'].links[0].from_socket
colour = nt.nodes.new('ShaderNodeHueSaturation')
colour.inputs['Saturation'].default_value = .90
colour.inputs['Value'].default_value = 1.12
nt.links.new(base, colour.inputs['Color'])
nt.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
rough_source = shader.inputs['Roughness'].links[0].from_socket
rough = nt.nodes.new('ShaderNodeMath'); rough.operation = 'MAXIMUM'
rough.inputs[1].default_value = .85
nt.links.new(rough_source, rough.inputs[0]); nt.links.new(rough.outputs[0], shader.inputs['Roughness'])
shader.inputs['Specular IOR Level'].default_value = .12
bpy.data.lights['sun'].energy = 2.6
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.78, .77, .72, 1)
bg.inputs[1].default_value = 1.45
ground = scope['scope']['make_ground']('same_flat_review', -8, 8, 0, 0, 0, mat, sub=1)
for vertex in ground.data.vertices:
    vertex.co.x = -8 + (vertex.co.x + 8) * 24
    vertex.co.y = 8 + (vertex.co.y - 8) * 24
assert len(ground.data.vertices) == 4 and all(v.co.z == 0 for v in ground.data.vertices)
scene.render.resolution_x = 2048; scene.render.resolution_y = 1024
camera.data.ortho_scale = 512 / scope['scope']['PPU']
back = camera.rotation_euler.to_matrix() @ Vector((0, 0, 1))
camera.location = Vector((4, -4, 0)) + back * 50
# Save raw PBR shading as well as the lightly sharpened proof, so the finish
# is independently inspectable and never confused with source-map changes.
scene.render.filepath = str(OUT / 'arid_raw.png')
bpy.ops.render.render(write_still=True)
if hasattr(scene, 'compositing_node_group'):
    tree = bpy.data.node_groups.new('Dirt gentle sharpen', 'CompositorNodeTree')
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    output = tree.nodes.new('NodeGroupOutput')
else:
    scene.use_nodes = True; tree = scene.node_tree; tree.nodes.clear()
    output = tree.nodes.new('CompositorNodeComposite')
layer = tree.nodes.new('CompositorNodeRLayers')
sharp = tree.nodes.new('CompositorNodeFilter')
if sharp.inputs.get('Type'):
    sharp.inputs['Type'].default_value = 'Diamond Sharpen'
else: sharp.filter_type = 'SHARPEN'
sharp.inputs['Factor'].default_value = .10
tree.links.new(layer.outputs['Image'], sharp.inputs['Image'])
tree.links.new(sharp.outputs['Image'], output.inputs['Image'])
scene.render.filepath = str(OUT / 'arid_sharp.png')
bpy.ops.render.render(write_still=True)
inputs = [Path(__file__), reference, ROOT / 'tools/render_ground.py', scope['source']]
inputs += list((scope['source'].parent / 'textures').glob('*'))
(OUT / 'manifest.json').write_text(json.dumps({
    'state': 'PROPOSED', 'installed': False, 'sprite_export': False,
    'source_maps_modified': False, 'geometry_z': 0, 'grass': False,
    'mapping_metres': 4, 'normal_strength': 1, 'material_saturation': .90,
    'material_value': 1.12, 'roughness_minimum': .85, 'specular_ior_level': .12,
    'sun': 2.6, 'sky': 1.45, 'sky_rgb': [.78, .77, .72],
    'sharpen_filter': 'Diamond Sharpen', 'sharpen_filter_factor': .10,
    'camera': {'elevation': 30, 'azimuth': 45, 'orthographic_scale': camera.data.ortho_scale,
               'resolution': [2048, 1024], 'native_equivalent': [512, 256]},
    'samples': scene.cycles.samples,
    'inputs': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
}, indent=2) + '\n')
print('DIRT_ARID_R4_COMPLETE', flush=True)
