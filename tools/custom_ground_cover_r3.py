"""Visible patchy cover on flat Earth: supplied leafy material + grass meshes.

Headless Blender -- --type earth --ss 4 --samples 24
Review only. No generated images, displacement, warped planes or installation.
"""
from pathlib import Path
import json,math,hashlib
import bpy
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/custom_ground_flat_r2.py'
code=source.read_text(encoding='utf-8').split("scope['main']()",1)[0]
code=code.replace('custom_ground_flat_r2','custom_ground_cover_r3')
exec(compile(code,str(source),'exec'))
# R2's under-one-percent mesh coverage was barely readable. Group low source
# clumps into several patches, without stretching the mesh or tile plane.
cfg.update(count=(14,18),scale=(.90,1.10),dead=.30,hsv=(.50,1.20,1.35))
original_flat_material=scope['ground_material']
def patch_material():
    mat=original_flat_material();nt=mat.node_tree;n=nt.nodes;l=nt.links
    bs=n['Principled BSDF'];base=bs.inputs['Base Color'].links[0].from_socket
    geometry=n.new('ShaderNodeNewGeometry')
    mapping=n.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(1.5,1.5,1.5)
    l.new(geometry.outputs['Position'],mapping.inputs['Vector'])
    tex=n.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_diff_4k.jpg'))
    l.new(mapping.outputs['Vector'],tex.inputs['Vector'])
    tex.image.colorspace_settings.name='sRGB'
    tint=n.new('ShaderNodeHueSaturation');tint.inputs['Saturation'].default_value=1.25
    tint.inputs['Value'].default_value=.95;l.new(tex.outputs['Color'],tint.inputs['Color'])
    warm=n.new('ShaderNodeMixRGB');warm.blend_type='MULTIPLY';warm.inputs[0].default_value=1.
    warm.inputs[2].default_value=(.80,1.10,.62,1)
    l.new(tint.outputs['Color'],warm.inputs[1])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.0
    noise.inputs['Detail'].default_value=2.2;noise.inputs['Roughness'].default_value=.65
    l.new(geometry.outputs['Position'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.43
    ramp.color_ramp.elements[0].color=(0,0,0,1)
    ramp.color_ramp.elements[1].position=.58;ramp.color_ramp.elements[1].color=(1,1,1,1)
    l.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    mix=n.new('ShaderNodeMixRGB');l.new(ramp.outputs['Color'],mix.inputs[0])
    l.new(base,mix.inputs[1]);l.new(warm.outputs['Color'],mix.inputs[2])
    l.new(mix.outputs['Color'],bs.inputs['Base Color'])
    # No normal/displacement input. All apparent foliage lies on the flat plane.
    assert not bs.inputs['Normal'].is_linked
    return mat
scope['ground_material']=patch_material
placements=[]
def patch_scatter(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    assert H==0. and not is_stone
    centres=[(.25,.28),(.74,.30),(.46,.76)]
    rng.shuffle(centres);objects=[]
    for k in range(count):
        u,v=centres[k%3];a=max(.12,min(.88,u+rng.uniform(-.17,.17)))
        b=max(.12,min(.88,v+rng.uniform(-.17,.17)))
        proto=rng.choice(protos);bb=[Vector(p) for p in proto.bound_box]
        height=max(p.z for p in bb)-min(p.z for p in bb)
        scale=rng.uniform(*scale_rng)*min(1.,.12/height);angle=rng.uniform(0,2*math.pi)
        for attempt in range(24):
            root=scope['tile_world'](gx,gy,r,c,a,b);root.z=.001
            transform=Matrix.Translation(root)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
            corners=[transform@p for p in bb];px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)<h-1.5:break
            a=min(.92,a+.025);b=min(.92,b+.025)
        assert max(y for x,y in px)<h-1.5
        ob=bpy.data.objects.new('groundcover_grass',proto.data);ob.matrix_world=transform
        bpy.context.scene.collection.objects.link(ob);objects.append(ob)
        placements.append({'tile':[r,c],'root':[a,b],'root_z':.001,'source':proto.name,
                           'uniform_scale':scale,'rotation_z':angle,
                           'height_px':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    return objects
scope['scatter']=patch_scatter
scope['main']()
inputs=[source,ROOT/'tools/render_ground.py',ROOT/'tools/tile_land_macros_specs.json',
        *[ROOT/'assets_src'/f'{name}_4k'/f'{name}_4k.blend' for name in ('grass_medium_01','grass_medium_02','withered_grass','leafy_grass')],
        ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_diff_4k.jpg']
recipe={'state':'PROPOSED','surface':'flat four-vertex plane, z=0',
        'cover':'supplied Leafy Grass material blended into irregular surface patches',
        'cover_noise':{'scale':3.0,'detail':2.2,'thresholds':[.43,.58]},
        'ground_normal_map':False,'ground_displacement':False,'clumps_per_tile':[14,18],
        'grass_transform':'rigid translation, Z rotation and uniform scale',
        'source_selection':selected,'placements':placements,'ground_checks':ground_checks,
        'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        'installation':'not installed'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('COVER_COMPLETE '+json.dumps({'frames':len(ground_checks),'placements':len(placements)}),flush=True)
