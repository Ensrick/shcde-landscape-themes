"""Recover source PBR detail before attempting native tile variants.

Headless Blender --type earth --samples 64. No native sprite export/install.
Render original albedo/roughness/normals, plus the original two-sample method.
"""
from pathlib import Path
import hashlib, json, math
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/dirt_pbr_r3'
OUT.mkdir(parents=True, exist_ok=True)
reference = ROOT / 'tools/render_ground.py'
scope = {'__file__': str(reference), '__name__': 'pbr_reference'}
exec(compile(reference.read_text().rsplit('\nmain()', 1)[0], str(reference), 'exec'), scope)
scene, camera = scope['reset']()
scene.render.image_settings.color_depth = '8'
source = ROOT / 'assets_src/dirt_4k/dirt_4k.blend'
before = set(i.name for i in bpy.data.images)
with bpy.data.libraries.load(str(source), link=False) as (src, dst):
    dst.materials = list(src.materials)
scope['abs_images'](str(source.parent), before)
original = next(m for m in dst.materials if m and m.use_nodes and any(
    n.type == 'TEX_IMAGE' and n.image and 'dirt_diff' in n.image.name for n in m.node_tree.nodes))
images = {key: next(n.image for n in original.node_tree.nodes
                    if n.type == 'TEX_IMAGE' and n.image and key in n.image.name)
          for key in ('dirt_diff', 'dirt_rough', 'dirt_nor')}
original_nodes = [{'name': n.name, 'type': n.type,
                   'image': n.image.name if n.type == 'TEX_IMAGE' and n.image else None,
                   'strength': n.inputs['Strength'].default_value if n.type == 'NORMAL_MAP' else None}
                  for n in original.node_tree.nodes]


def pbr_material(period, dual):
    """Untouched source maps, with original two-sample blend optional."""
    material = bpy.data.materials.new(f'Dirt source PBR {period}m dual={dual}')
    material.use_nodes = True
    nt = material.node_tree; N = nt.nodes; L = nt.links
    shader = N['Principled BSDF']; position = N.new('ShaderNodeNewGeometry')
    mappings = []
    angles = (0, 37) if dual else (0,)
    for angle in angles:
        mapping = N.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (1 / period,) * 3
        mapping.inputs['Rotation'].default_value = (0, 0, math.radians(angle))
        mapping.inputs['Location'].default_value = (.31, .57, 0) if angle else (0, 0, 0)
        L.new(position.outputs['Position'], mapping.inputs['Vector'])
        mappings.append(mapping)
    if dual:
        noise = N.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = .9 / period
        noise.inputs['Detail'].default_value = 2
        L.new(position.outputs['Position'], noise.inputs['Vector'])
        mask = N.new('ShaderNodeMapRange')
        mask.inputs['From Min'].default_value = .42
        mask.inputs['From Max'].default_value = .58
        L.new(noise.outputs['Fac'], mask.inputs['Value'])
    for key, image in images.items():
        samples = []
        for angle, mapping in zip(angles, mappings):
            tex = N.new('ShaderNodeTexImage'); tex.image = image
            tex.interpolation = 'Cubic'; L.new(mapping.outputs['Vector'], tex.inputs['Vector'])
            color = tex.outputs['Color']
            if key == 'dirt_nor' and angle:
                dec = N.new('ShaderNodeVectorMath'); dec.operation = 'SUBTRACT'
                dec.inputs[1].default_value = (.5, .5, .5); L.new(color, dec.inputs[0])
                rot = N.new('ShaderNodeVectorRotate'); rot.rotation_type = 'AXIS_ANGLE'
                rot.inputs['Axis'].default_value = (0, 0, 1)
                rot.inputs['Angle'].default_value = -math.radians(angle)
                L.new(dec.outputs['Vector'], rot.inputs['Vector'])
                enc = N.new('ShaderNodeVectorMath'); enc.operation = 'ADD'
                enc.inputs[1].default_value = (.5, .5, .5)
                L.new(rot.outputs['Vector'], enc.inputs[0]); color = enc.outputs['Vector']
            samples.append(color)
        if dual:
            mix = N.new('ShaderNodeMixRGB')
            L.new(mask.outputs[0], mix.inputs[0])
            L.new(samples[0], mix.inputs[1]); L.new(samples[1], mix.inputs[2])
            color = mix.outputs[0]
        else: color = samples[0]
        if key == 'dirt_diff': L.new(color, shader.inputs['Base Color'])
        elif key == 'dirt_rough': L.new(color, shader.inputs['Roughness'])
        else:
            normal = N.new('ShaderNodeNormalMap'); normal.space = 'WORLD'
            normal.inputs['Strength'].default_value = 1
            L.new(color, normal.inputs['Color']); L.new(normal.outputs[0], shader.inputs['Normal'])
    shader.inputs['Specular IOR Level'].default_value = .2
    return material


bpy.data.lights['sun'].energy = 1.8
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.78, .75, .68, 1)
bg.inputs[1].default_value = 1.65
cases = [('source_2m', 2., False), ('source_4m', 4., False),
         ('source_6m', 6., False), ('original_blend_4m', 4., True)]
ground = scope['make_ground']('flat_source_review', -8, 8, 0, 0, 0, pbr_material(2, False), sub=1)
for v in ground.data.vertices:
    v.co.x = -8 + (v.co.x + 8) * 24
    v.co.y = 8 + (v.co.y - 8) * 24
assert len(ground.data.vertices) == 4 and all(v.co.z == 0 for v in ground.data.vertices)
scene.render.resolution_x = 2048; scene.render.resolution_y = 1024
camera.data.ortho_scale = 512 / scope['PPU']
back = camera.rotation_euler.to_matrix() @ Vector((0, 0, 1))
camera.location = Vector((4, -4, 0)) + back * 50
for name, period, dual in cases:
    ground.data.materials.clear(); ground.data.materials.append(pbr_material(period, dual))
    scene.render.filepath = str(OUT / f'{name}.png')
    bpy.ops.render.render(write_still=True)
inputs = [Path(__file__), reference, source] + list((source.parent / 'textures').glob('*'))
manifest = {'state': 'PROPOSED', 'installed': False, 'sprite_export': False,
            'source_maps_modified': False, 'four_vertex_plane_z': 0, 'grass': False,
            'cases': cases, 'source_nodes': original_nodes,
            'camera': {'projection': 'orthographic', 'elevation_degrees': 30,
                       'orientation_degrees': 45, 'native_equivalent': [512, 256], 'supersampling': 4},
            'normal_strength': 1, 'sun': 1.8, 'sky': 1.65, 'sky_rgb': [.78, .75, .68],
            'view': 'Standard', 'samples': scene.cycles.samples,
            'inputs': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('DIRT_PBR_R3_COMPLETE', flush=True)
