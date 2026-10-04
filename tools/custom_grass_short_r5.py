"""R5: short, spread-out, dry brown source grass on unchanged flat soil."""
from pathlib import Path
import json,math,hashlib
import bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/custom_grass_mesh_r4.py'
code=source.read_text(encoding='utf-8').rsplit("scope['main']()",1)[0]
code=code.replace('custom_grass_mesh_r4','custom_grass_short_r5')
exec(compile(code,str(source),'exec'))
cfg.update(count=(14,18),scale=(.85,1.05),dead=.95,hsv=(.50,.85,1.30))
base_loader=scope['load_clumps']
def load_dry_source_grass(names):
    protos=base_loader(names)
    for mat in bpy.data.materials:
        if not mat.name.startswith('grass_medium') or not mat.node_tree:continue
        for bs in [node for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED']:
            color=bs.inputs['Base Color']
            if not color.is_linked:continue
            source_socket=color.links[0].from_socket
            warm=mat.node_tree.nodes.new('ShaderNodeMixRGB');warm.name='R5 dry brown tint'
            warm.blend_type='MULTIPLY';warm.inputs[0].default_value=1.
            warm.inputs[2].default_value=(1.08,.86,.64,1)
            mat.node_tree.links.new(source_socket,warm.inputs[1])
            mat.node_tree.links.new(warm.outputs['Color'],color)
    return protos
scope['load_clumps']=load_dry_source_grass
placements=[];prototype_measurements={}

def spread_short_grass(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    assert H==0. and not is_stone
    # One root per jittered site. No clamping multiple roots onto an inner ring.
    sites=[((i+.5)/5,(j+.5)/5) for i in range(5) for j in range(5)]
    rng.shuffle(sites);objects=[]
    for a,b in sites[:count]:
        a+=rng.uniform(-.018,.018);b+=rng.uniform(-.018,.018)
        proto=rng.choice(protos);bb=[Vector(p) for p in proto.bound_box]
        native_h=max(p.z for p in bb)-min(p.z for p in bb)
        assert native_h>0
        normalization=min(1.10,.15/native_h)
        scale=rng.uniform(*scale_rng)*normalization
        prototype_measurements[proto.name]={'native_height':native_h,'uniform_normalization':normalization}
        angle=rng.uniform(0,2*math.pi)
        relative=[(Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb)))))@p for p in bb]
        # Contain the entire source clump in the world tile without bending it.
        amin=.012-min(p.x for p in relative)/scope['S'];amax=.988-max(p.x for p in relative)/scope['S']
        bmin=.012+max(p.y for p in relative)/scope['S'];bmax=.988+min(p.y for p in relative)/scope['S']
        a=max(amin,min(amax,a));b=max(bmin,min(bmax,b))
        for attempt in range(30):
            root=scope['tile_world'](gx,gy,r,c,a,b);root.z=.001
            transform=Matrix.Translation(root)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
            corners=[transform@p for p in bb];px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)<h-1.5 and min(x for x,y in px)>1 and max(x for x,y in px)<63:break
            if max(y for x,y in px)>=h-1.5:a=min(amax,a+.02);b=min(bmax,b+.02)
            if min(x for x,y in px)<=1:a=min(amax,a+.02);b=max(bmin,b-.02)
            if max(x for x,y in px)>=63:a=max(amin,a-.02);b=min(bmax,b+.02)
        assert max(y for x,y in px)<h-1.5 and min(x for x,y in px)>1 and max(x for x,y in px)<63
        ob=bpy.data.objects.new('short_dry_grass',proto.data);ob.matrix_world=transform
        bpy.context.scene.collection.objects.link(ob);objects.append(ob)
        placements.append({'tile':[r,c],'root':[a,b],'root_z':.001,'source':proto.name,'uniform_scale':scale,'rotation_z':angle,
                           'height_px':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    return objects
scope['scatter']=spread_short_grass
scope['main']()
inputs=[ROOT/'tools/custom_grass_short_r5.py',ROOT/'tools/custom_grass_mesh_r4.py',ROOT/'tools/custom_ground_flat_r2.py',ROOT/'tools/render_ground.py',ROOT/'tools/tile_land_macros_specs.json',
        *[ROOT/'assets_src'/f'{n}_4k'/f'{n}_4k.blend' for n in ('grass_medium_01','grass_medium_02','withered_grass')]]
recipe={'state':'PROPOSED','surface':'flat four-vertex soil plane, Z=0',
        'grass':'actual source meshes, shorter and spread over the tile; dry brown material',
        'dead_amount':.95,'hsv':[.50,.85,1.30],'brown_tint':[1.08,.86,.64],
        'root_distribution':'one per jittered site in a 5x5 grid; complete clump contained in tile',
        'grass_transform':'translation, Z rotation, uniform scale only',
        'ground_displacement':False,'ground_normal_map':False,
        'source_selection':selected,'placements':placements,'prototype_measurements':prototype_measurements,
        'ground_checks':ground_checks,'clumps_per_tile':[14,18],
        'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},'installation':'not installed'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('SHORT_DRY_GRASS_COMPLETE '+json.dumps({'frames':len(ground_checks),'clumps':len(placements)}),flush=True)
