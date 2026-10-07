"""Pronounced sunny Greek-country mineral variation on 3D source materials."""
from pathlib import Path
import math

import bpy

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'assets_src/terrain_texture_r8'
INPUTS = sorted(p for p in ASSET.iterdir() if p.is_file()) + [Path(__file__)]


def texture(tree, name, vector, projection='FLAT'):
    node = tree.nodes.new('ShaderNodeTexImage')
    node.name = 'R8 AI source variation - ' + name
    node.image = bpy.data.images.load(str(ASSET / f'{name}_variation.png'), check_existing=True)
    node.image.colorspace_settings.name = 'Non-Color'
    node.extension = 'REPEAT'
    node.interpolation = 'Linear'
    node.projection = projection
    if projection == 'BOX':
        node.projection_blend = .35
    tree.links.new(vector, node.inputs['Vector'])
    twice = tree.nodes.new('ShaderNodeMixRGB')
    twice.blend_type = 'MULTIPLY'
    twice.inputs[0].default_value = 1
    twice.inputs[2].default_value = (2, 2, 2, 1)
    tree.links.new(node.outputs['Color'], twice.inputs[1])
    return twice.outputs[0]


def multiply_base(tree, shader, colour, amount):
    base = shader.inputs['Base Color'].links[0].from_socket
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.name = 'R8 pronounced dusty mineral colour, original grain retained'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = amount
    tree.links.new(base, mix.inputs[1])
    tree.links.new(colour, mix.inputs[2])
    tree.links.new(mix.outputs[0], shader.inputs['Base Color'])


def soil(material):
    tree = material.node_tree
    shader = tree.nodes['Principled BSDF']
    normal = shader.inputs['Normal'].links[0].from_socket
    rough = shader.inputs['Roughness'].links[0].from_socket
    geometry = tree.nodes.new('ShaderNodeNewGeometry')
    samples = []
    for period, angle, offset in [(12., 0., (.13, .57, 0)), (29., 37., (.61, .29, 0))]:
        mapping = tree.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (1 / period,) * 3
        mapping.inputs['Rotation'].default_value = (0, 0, math.radians(angle))
        mapping.inputs['Location'].default_value = offset
        tree.links.new(geometry.outputs['Position'], mapping.inputs['Vector'])
        samples.append(texture(tree, 'soil', mapping.outputs['Vector']))
    blend = tree.nodes.new('ShaderNodeMixRGB')
    blend.inputs[0].default_value = .15
    for i, colour in enumerate(samples):
        tree.links.new(colour, blend.inputs[i + 1])
    multiply_base(tree, shader, blend.outputs[0], .98)
    assert shader.inputs['Normal'].links[0].from_socket == normal
    assert shader.inputs['Roughness'].links[0].from_socket == rough
    return {'source': 'assets_src/terrain_texture_r8/soil_variation.png',
            'mapping_metres': [12, 29], 'second_sample_rotation': 37,
            'second_sample_blend': .15, 'linear_multiplier_blend': .98,
            'original_diffuse_normal_roughness_retained': True,
            'displacement_added': False, 'applied_to_source_material_not_render': True}


def stone(material):
    tree = material.node_tree
    shader = tree.nodes['Principled BSDF']
    normal = shader.inputs['Normal'].links[0].from_socket
    info = tree.nodes.new('ShaderNodeObjectInfo')
    coords = tree.nodes.new('ShaderNodeTexCoord')
    phase = tree.nodes.new('ShaderNodeVectorMath')
    phase.operation = 'ADD'
    tree.links.new(coords.outputs['Generated'], phase.inputs[0])
    tree.links.new(info.outputs['Random'], phase.inputs[1])
    colour = texture(tree, 'limestone', phase.outputs['Vector'], 'BOX')
    multiply_base(tree, shader, colour, .85)
    # Independent mineral tint per stone: most stay sandy limestone; some are
    # browner or cooler grey. A linear RGB multiplier keeps existing shading.
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    palette = [(0., (1.02, .72, .49, 1)), (.25, (1.03, .87, .69, 1)),
               (.55, (1., 1., .97, 1)), (.80, (.67, .77, .88, 1)),
               (1., (.70, .71, .72, 1))]
    for i, (position, rgba) in enumerate(palette):
        stop = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(position)
        stop.position = position
        stop.color = rgba
    tree.links.new(info.outputs['Random'], ramp.inputs['Fac'])
    multiply_base(tree, shader, ramp.outputs['Color'], .85)
    base_rough = tree.nodes.new('ShaderNodeMapRange')
    base_rough.inputs['To Min'].default_value = .48
    base_rough.inputs['To Max'].default_value = .94
    tree.links.new(info.outputs['Random'], base_rough.inputs['Value'])
    shader.inputs['Specular IOR Level'].default_value = .25
    tree.links.new(base_rough.outputs[0], shader.inputs['Roughness'])
    assert shader.inputs['Normal'].links[0].from_socket == normal
    assert shader.inputs['Metallic'].default_value == 0
    return {'source': 'assets_src/terrain_texture_r8/limestone_variation.png',
            'projection': 'box, generated coordinates, individual random phase',
            'linear_multiplier_blend': .85, 'per_stone_linear_tint_ramp': palette,
            'roughness_range': [.48, .94], 'specular_ior_level': .25,
            'metallic': 0, 'original_bumps_retained': True,
            'geometry_note': 'Existing geometry unchanged; Thin/Thick additions separately recorded'}
