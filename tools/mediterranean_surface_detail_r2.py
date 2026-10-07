"""Original per-object limestone and grass surface variation, applied in 3D."""
import bpy


def grass_detail(materials):
    visited=set()
    records=[]
    def visit(tree):
        if tree.as_pointer() in visited:
            return
        visited.add(tree.as_pointer())
        for node in list(tree.nodes):
            if node.type=='GROUP' and node.node_tree:
                visit(node.node_tree)
            if node.name!='Green or dry brown by individual clump':
                continue
            targets=[link.to_socket for link in list(node.outputs[0].links)]
            assert targets
            info=tree.nodes.new('ShaderNodeObjectInfo')
            info.name='R2 independent texture phase per plant'
            uv=tree.nodes.new('ShaderNodeTexCoord')
            phase=tree.nodes.new('ShaderNodeMath')
            phase.operation='MULTIPLY'
            phase.inputs[1].default_value=113.
            tree.links.new(info.outputs['Random'],phase.inputs[0])
            noise=tree.nodes.new('ShaderNodeTexNoise')
            noise.name='R2 blade grain; original UVs and PBR textures retained'
            noise.noise_dimensions='4D'
            noise.inputs['Scale'].default_value=18.
            noise.inputs['Detail'].default_value=2.
            tree.links.new(uv.outputs['UV'],noise.inputs['Vector'])
            tree.links.new(phase.outputs[0],noise.inputs['W'])
            tone=tree.nodes.new('ShaderNodeMapRange')
            tone.inputs['From Min'].default_value=.25
            tone.inputs['From Max'].default_value=.75
            tone.inputs['To Min'].default_value=.70
            tone.inputs['To Max'].default_value=1.22
            tone.clamp=True
            tree.links.new(noise.outputs['Fac'],tone.inputs['Value'])
            grain=tree.nodes.new('ShaderNodeHueSaturation')
            grain.name='R2 surface texture variation over source blade luminance'
            tree.links.new(node.outputs[0],grain.inputs['Color'])
            tree.links.new(tone.outputs[0],grain.inputs['Value'])
            dark=tree.nodes.new('ShaderNodeHueSaturation')
            dark.name='R2 optional darker green clumps - Earth and Rocky only'
            dark.inputs['Value'].default_value=.62
            dark.inputs['Saturation'].default_value=1.05
            tree.links.new(grain.outputs[0],dark.inputs['Color'])
            selector=tree.nodes.new('ShaderNodeSeparateColor')
            tree.links.new(info.outputs['Color'],selector.inputs['Color'])
            mix=tree.nodes.new('ShaderNodeMixRGB')
            tree.links.new(selector.outputs['Green'],mix.inputs[0])
            tree.links.new(grain.outputs[0],mix.inputs[1])
            tree.links.new(dark.outputs[0],mix.inputs[2])
            for target in targets:
                tree.links.new(mix.outputs[0],target)
            records.append({'tree':tree.name,'targets':len(targets)})
    for material in materials.values():
        visit(material.node_tree)
    assert records,'No grass shader selected'
    return {'authoring_source':'tools/mediterranean_surface_detail_r2.py',
        'source_alpha_normal_roughness_uv_retained':True,
        'detail':'source blade texture luminance plus 4D UV grain with independent object phase',
        'noise_scale':18.,'noise_detail':2.,'phase_multiplier':113.,
        'grain_value_range':[.70,1.22],'noise_remap_range':[.25,.75],
        'dark_green_linear_value':.62,'dark_green_saturation':1.05,'modified_trees':records}


def limestone_material():
    from mathutils import Vector
    material=bpy.data.materials.new('R2 original limestone - varied mineral grain and fractured faces')
    material.use_nodes=True
    nt=material.node_tree
    shader=nt.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.18
    coords=nt.nodes.new('ShaderNodeTexCoord')
    info=nt.nodes.new('ShaderNodeObjectInfo')
    phase=nt.nodes.new('ShaderNodeMath')
    phase.operation='MULTIPLY'
    phase.inputs[1].default_value=97.
    nt.links.new(info.outputs['Random'],phase.inputs[0])
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.noise_dimensions='4D'
    noise.inputs['Scale'].default_value=4.5
    noise.inputs['Detail'].default_value=3.
    nt.links.new(coords.outputs['Generated'],noise.inputs['Vector'])
    nt.links.new(phase.outputs[0],noise.inputs['W'])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    palette=((.20,(68,66,58)),(.43,(107,103,88)),(.60,(146,137,113)),(.80,(174,164,140)))
    def linear(v):
        s=v/255.
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    for i,(position,rgb) in enumerate(palette):
        stop=ramp.color_ramp.elements[0] if i==0 else ramp.color_ramp.elements.new(position)
        stop.position=position
        stop.color=tuple(linear(v) for v in rgb)+(1.,)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    shade=nt.nodes.new('ShaderNodeHueSaturation')
    value=nt.nodes.new('ShaderNodeMapRange')
    value.inputs['To Min'].default_value=.72
    value.inputs['To Max'].default_value=1.15
    nt.links.new(info.outputs['Random'],value.inputs['Value'])
    nt.links.new(ramp.outputs['Color'],shade.inputs['Color'])
    nt.links.new(value.outputs[0],shade.inputs['Value'])
    nt.links.new(shade.outputs[0],shader.inputs['Base Color'])
    rough=nt.nodes.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value=.72
    rough.inputs['To Max'].default_value=.96
    nt.links.new(noise.outputs['Fac'],rough.inputs['Value'])
    nt.links.new(rough.outputs[0],shader.inputs['Roughness'])
    coarse=nt.nodes.new('ShaderNodeBump')
    coarse.inputs['Strength'].default_value=.34
    coarse.inputs['Distance'].default_value=.012
    nt.links.new(noise.outputs['Fac'],coarse.inputs['Height'])
    fine=nt.nodes.new('ShaderNodeTexNoise')
    fine.noise_dimensions='4D'
    fine.inputs['Scale'].default_value=30.
    fine.inputs['Detail'].default_value=2.
    nt.links.new(coords.outputs['Generated'],fine.inputs['Vector'])
    nt.links.new(phase.outputs[0],fine.inputs['W'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.003
    nt.links.new(fine.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(coarse.outputs[0],bump.inputs['Normal'])
    nt.links.new(bump.outputs[0],shader.inputs['Normal'])
    return material,{'authoring_source':'tools/mediterranean_surface_detail_r2.py',
        'palette_srgb':[list(rgb) for pos,rgb in palette],
        'coarse_noise_scale':4.5,'fine_noise_scale':30.,'noise_dimensions':'4D',
        'per_object_phase_multiplier':97.,'per_object_value_range':[.72,1.15],
        'roughness_range':[.72,.96],'bump_strengths':[.34,.24],'bump_distances':[.012,.003]}
