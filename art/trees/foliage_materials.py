"""Shared R3 leaf-material recipe, authored in Blender rather than on sprites."""
PRESET = {'saturation': 1.3, 'value': 1.5, 'roughness_min': .30,
          'roughness_max': .55, 'roughness_default': .42, 'specular': .45,
          'coat': .08, 'coat_roughness': .4, 'subsurface': .05}

def apply(materials):
    names = []
    for mat in materials:
        if not mat.use_nodes or 'WITHERED' in mat.name or not ('Leaf' in mat.name or 'FOLIAGE' in mat.name):
            continue
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        assert not nodes.get('R3_leaf_colour'), f'Material already adjusted: {mat.name}'
        for shader in [n for n in nodes if n.type == 'BSDF_PRINCIPLED']:
            color = shader.inputs['Base Color']
            adjustment = nodes.new('ShaderNodeHueSaturation')
            adjustment.name = 'R3_leaf_colour'
            adjustment.inputs['Saturation'].default_value = PRESET['saturation']
            adjustment.inputs['Value'].default_value = PRESET['value']
            if color.is_linked:
                links.new(color.links[0].from_socket, adjustment.inputs['Color'])
            else:
                adjustment.inputs['Color'].default_value = color.default_value
            links.new(adjustment.outputs['Color'], color)
            rough = shader.inputs['Roughness']
            if rough.is_linked:
                remap = nodes.new('ShaderNodeMapRange'); remap.name = 'R3_leaf_roughness'
                links.new(rough.links[0].from_socket, remap.inputs['Value'])
                remap.inputs['To Min'].default_value = PRESET['roughness_min']
                remap.inputs['To Max'].default_value = PRESET['roughness_max']
                links.new(remap.outputs[0], rough)
            else:
                rough.default_value = PRESET['roughness_default']
            shader.inputs['Specular IOR Level'].default_value = PRESET['specular']
            shader.inputs['Coat Weight'].default_value = PRESET['coat']
            shader.inputs['Coat Roughness'].default_value = PRESET['coat_roughness']
            if shader.inputs.get('Weight') is not None:
                shader.inputs['Weight'].default_value = 1.
            shader.inputs['Subsurface Weight'].default_value = PRESET['subsurface']
        names.append(mat.name)
    assert names, 'No living leaf materials found'
    return names
