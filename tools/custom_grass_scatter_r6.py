"""R6: balanced source-clump mix with irregular, separated random roots."""
from pathlib import Path
import json,math,hashlib
import bpy
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/custom_grass_short_r5.py'
code=source.read_text(encoding='utf-8').rsplit("scope['main']()",1)[0]
code=code.replace('custom_grass_short_r5','custom_grass_scatter_r6')
exec(compile(code,str(source),'exec'))
cfg.update(count=(16,16),scale=(.97,1.03))
placements=[];prototype_measurements={};bags={};world_roots={}

def irregular_balanced_scatter(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    assert H==0. and not is_stone and count==16
    # Each tile gets the same source mix. Positions/rotations are independent.
    lookup={p.name:p for p in protos}
    bag=sorted(protos,key=lambda p:p.name)
    for name in ('grass_medium_01_geonodes_mid_c_LOD1','grass_medium_01_geonodes_small_b_LOD1','grass_medium_02_a'):
        bag.append(lookup[name])
    assert len(bag)==16
    bag_names=sorted(p.name for p in bag);bags[f'{gx},{gy},{r},{c}']=bag_names
    rng.shuffle(bag);objects=[]
    roots=world_roots.setdefault((gx,gy),[])
    for proto in bag:
        bb=[Vector(p) for p in proto.bound_box]
        native_h=max(p.z for p in bb)-min(p.z for p in bb)
        normalization=min(1.10,.15/native_h)
        scale=rng.uniform(*scale_rng)*normalization;angle=rng.uniform(0,2*math.pi)
        prototype_measurements[proto.name]={'native_height':native_h,'uniform_normalization':normalization}
        local=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
        relative=[local@p for p in bb]
        amin=.015-min(p.x for p in relative)/scope['S'];amax=.985-max(p.x for p in relative)/scope['S']
        bmin=.015+max(p.y for p in relative)/scope['S'];bmax=.985+min(p.y for p in relative)/scope['S']
        assert amin<amax and bmin<bmax
        candidates=[]
        # Best of 12 admissible random candidates: even separation without
        # snapping any root to a grid, an axis, or a shared boundary line.
        for attempt in range(1200):
            a=rng.uniform(amin,amax);b=rng.uniform(bmin,bmax)
            root=scope['tile_world'](gx,gy,r,c,a,b);root.z=.001
            corners=[Matrix.Translation(root)@p for p in relative]
            px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)>=h-1.5 or min(x for x,y in px)<=1 or max(x for x,y in px)>=63:continue
            distance=min(((root.x-x)**2+(root.y-y)**2 for x,y in roots),default=1.)
            candidates.append((distance,a,b,root,corners))
            if len(candidates)==12:break
        assert candidates,'No admissible unclipped grass root'
        distance,a,b,root,corners=max(candidates,key=lambda p:p[0])
        roots.append((root.x,root.y))
        ob=bpy.data.objects.new('irregular_dry_grass',proto.data);ob.matrix_world=Matrix.Translation(root)@local
        bpy.context.scene.collection.objects.link(ob);objects.append(ob)
        placements.append({'tile':[r,c],'group_origin':[gx,gy],'root':[a,b],'root_z':.001,'source':proto.name,
                           'uniform_scale':scale,'rotation_z':angle,'root_nearest_previous_distance':math.sqrt(distance),
                           'height_px':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    return objects
scope['scatter']=irregular_balanced_scatter
scope['main']()
assert len({tuple(v) for v in bags.values()})==1
inputs=[ROOT/'tools/custom_grass_scatter_r6.py',ROOT/'tools/custom_grass_short_r5.py',ROOT/'tools/custom_grass_mesh_r4.py',ROOT/'tools/custom_ground_flat_r2.py',ROOT/'tools/render_ground.py',ROOT/'tools/tile_land_macros_specs.json',
        *[ROOT/'assets_src'/f'{n}_4k'/f'{n}_4k.blend' for n in ('grass_medium_01','grass_medium_02','withered_grass')]]
recipe={'state':'PROPOSED','surface':'flat four-vertex soil plane, Z=0',
        'grass':'same short dry brown source meshes/materials as R5',
        'dead_amount':.95,'hsv':[.50,.85,1.30],'brown_tint':[1.08,.86,.64],
        'root_distribution':'irregular best-of-12 random placement, separated from current and adjacent-tile roots',
        'density_control':'16 clumps per frame; identical source mix, scale variation narrowed to .97–1.03',
        'grass_transform':'translation, Z rotation, uniform scale only','ground_displacement':False,'ground_normal_map':False,
        'source_selection':selected,'placements':placements,'prototype_measurements':prototype_measurements,
        'ground_checks':ground_checks,'clumps_per_tile':[16,16],'source_mix_per_tile':next(iter(bags.values())),
        'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},'installation':'not installed'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('IRREGULAR_GRASS_COMPLETE '+json.dumps({'frames':len(ground_checks),'clumps':len(placements)}),flush=True)
