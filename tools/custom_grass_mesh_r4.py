"""Actual source grass clumps on flat soil, no painted cover patches.

Headless Blender: -- --type earth --ss 4 --samples 24
"""
from pathlib import Path
import json,math,hashlib
import bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/custom_ground_flat_r2.py'
code=source.read_text(encoding='utf-8').split("scope['main']()",1)[0]
code=code.replace('custom_ground_flat_r2','custom_grass_mesh_r4')
exec(compile(code,str(source),'exec'))
cfg.update(count=(8,12),scale=(.85,1.05),dead=.25,hsv=(.50,1.20,1.35))
selected['grass_medium_01']=[n for n in available['grass_medium_01'] if 'geonodes_' in n and n.endswith('LOD1') and any('_'+t+'_' in n for t in ('large_a','large_b','large_c','mid_a','mid_b','mid_c','small_a','small_b'))]
cfg['clumps']=[(lib,n) for lib,names in selected.items() for n in names]
placements=[];prototype_measurements={}

def actual_grass_scatter(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    assert H==0. and not is_stone
    # Jittered grid creates distributed clumps rather than a painted patch.
    sites=[((i+.5)/4,(j+.5)/4) for i in range(4) for j in range(4)]
    rng.shuffle(sites);objects=[]
    for a,b in sites[:count]:
        a=max(.22,min(.78,a+rng.uniform(-.035,.035)))
        b=max(.22,min(.78,b+rng.uniform(-.035,.035)))
        proto=rng.choice(protos);bb=[Vector(p) for p in proto.bound_box]
        native_h=max(p.z for p in bb)-min(p.z for p in bb)
        assert native_h>0
        normalization=min(1.55,.24/native_h)
        scale=rng.uniform(*scale_rng)*normalization
        prototype_measurements[proto.name]={'native_height':native_h,'uniform_normalization':normalization,'native_width':max(p.x for p in bb)-min(p.x for p in bb)}
        angle=rng.uniform(0,2*math.pi)
        for attempt in range(30):
            root=scope['tile_world'](gx,gy,r,c,a,b);root.z=.001
            transform=Matrix.Translation(root)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
            corners=[transform@p for p in bb];px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)<h-1.5 and min(x for x,y in px)>1 and max(x for x,y in px)<63:break
            if max(y for x,y in px)>=h-1.5:a=min(.87,a+.025);b=min(.87,b+.025)
            if min(x for x,y in px)<=1:a+=.025;b-=.025
            if max(x for x,y in px)>=63:a-=.025;b+=.025
        assert max(y for x,y in px)<h-1.5 and min(x for x,y in px)>1 and max(x for x,y in px)<63,'Source clump would crop'
        ob=bpy.data.objects.new('actual_grass_clump',proto.data);ob.matrix_world=transform
        bpy.context.scene.collection.objects.link(ob);objects.append(ob)
        placements.append({'tile':[r,c],'root':[a,b],'root_z':.001,'source':proto.name,'uniform_scale':scale,'rotation_z':angle,
                           'height_px':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    assert len(objects)==count
    return objects
scope['scatter']=actual_grass_scatter
scope['main']()
inputs=[ROOT/'tools/custom_grass_mesh_r4.py',source,ROOT/'tools/render_ground.py',ROOT/'tools/tile_land_macros_specs.json',
        *[ROOT/'assets_src'/f'{n}_4k'/f'{n}_4k.blend' for n in ('grass_medium_01','grass_medium_02','withered_grass')]]
recipe={'state':'PROPOSED','surface':'flat soil plane, four vertices at Z=0',
        'grass':'actual supplied grass meshes only; no Leafy Grass cover texture',
        'ground_displacement':False,'ground_normal_map':False,'grass_transform':'translation, Z rotation, uniform scale',
        'source_selection':selected,'placements':placements,'prototype_measurements':prototype_measurements,
        'ground_checks':ground_checks,'clumps_per_tile':[8,12],
        'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},'installation':'not installed'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('ACTUAL_GRASS_COMPLETE '+json.dumps({'frames':len(ground_checks),'clumps':len(placements)}),flush=True)
