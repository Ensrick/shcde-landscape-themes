"""Flat Earth review, using user-supplied CC0 grass meshes as rigid instances.

Blender headless: -- --type earth --ss 4 --samples 24
No installation or production input edits. Tile plane never rises or bends.
"""
from pathlib import Path
import json, math, hashlib
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/custom_ground_flat_r2';OUT.mkdir(parents=True,exist_ok=True)
reference=ROOT/'tools/render_ground.py'
code=reference.read_text(encoding='utf-8').rsplit('\nmain()',1)[0]
code=code.replace('outdir = os.path.join(ROOT, "work", "renders", TYPE)',
                  'outdir = os.path.join(ROOT, "work", "custom_ground_flat_r2", "renders")')
code=code.replace('bpy.ops.render.render(write_still=True)', 'flat_review_render(sc)')
scope={'__file__':str(reference),'__name__':'flat_ground_reference'}
exec(compile(code,str(reference),'exec'),scope)
cfg=scope['CFG']
assert scope['TYPE']=='earth','This isolated review is Earth only'
cfg.update(count=(3,4),scale=(.72,.95),squash=(1.,1.),dome_k=0.,
           dead=.60,hsv=(.50,1.15,2.2),stones=0)
available={}
for lib in ('grass_medium_01','grass_medium_02'):
    path=ROOT/'assets_src'/f'{lib}_4k'/f'{lib}_4k.blend'
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        available[lib]=list(src.objects)
(OUT/'source_objects.json').write_text(json.dumps(available,indent=2),encoding='utf-8')

selected={}
for lib,names in available.items():
    if lib=='grass_medium_01':
        selected[lib]=[n for n in names if 'geonodes_' in n and n.endswith('LOD1') and any(t in n.lower() for t in ('small','mid_c'))]
    else:
        selected[lib]=[n for n in names if n in [lib+'_'+suffix for suffix in ('a','b','c','d','e')]]
assert selected['grass_medium_01'] and selected['grass_medium_02'],selected
cfg['clumps']=[(lib,n) for lib,names in selected.items() for n in names]

def load_actual_clumps(names):
    out={}
    for lib in sorted(set(l for l,_ in names)):
        path=ROOT/'assets_src'/f'{lib}_4k'/f'{lib}_4k.blend'
        before=set(i.name for i in bpy.data.images)
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            dst.objects=[n for l,n in names if l==lib]
        scope['abs_images'](str(path.parent),before)
        for name,ob in zip([n for l,n in names if l==lib],dst.objects):
            assert ob is not None,name
            ob.location=(0,0,0);out[(lib,name)]=ob
    for m in bpy.data.materials:
        if m.node_tree and m.name.startswith('grass_medium'):
            for node in m.node_tree.nodes:
                if node.type=='GROUP':
                    for key,value in {'Dead Amount':cfg['dead'],'Hue':cfg['hsv'][0],'Saturation':cfg['hsv'][1],'Value':cfg['hsv'][2]}.items():
                        if node.inputs.get(key):node.inputs[key].default_value=value
    return out

scope['load_clumps']=load_actual_clumps
scope['bump']=lambda a,b,H:0.
scope['solve_dome']=lambda target_px:0.
original_ground=scope['make_ground'];ground_checks=[]
def make_flat_ground(name,gx,gy,r,c,H,mat,sub=20):
    assert H==0.
    ob=original_ground(name,gx,gy,r,c,0.,mat,sub=1)
    z=[v.co.z for v in ob.data.vertices]
    assert len(z)==4 and all(value==0. for value in z)
    ground_checks.append({'id':int(name[1:]),'vertices':4,'z_min':min(z),'z_max':max(z),'faces':len(ob.data.polygons)})
    return ob
scope['make_ground']=make_flat_ground

original_material=scope['ground_material']
def flat_material():
    mat=original_material();bs=mat.node_tree.nodes['Principled BSDF']
    # No raised-ground illusion from the old normal-map material either.
    for link in list(bs.inputs['Normal'].links):mat.node_tree.links.remove(link)
    return mat
scope['ground_material']=flat_material
placements=[]
prototype_measurements={}

def scatter_on_plane(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    assert H==0. and not is_stone and squash==(1.,1.)
    sites=[(.25,.25),(.75,.25),(.25,.75),(.75,.75)]
    rng.shuffle(sites);objects=[]
    for a,b in sites[:count]:
        a+=rng.uniform(-.06,.06);b+=rng.uniform(-.06,.06)
        proto=rng.choice(protos);angle=rng.uniform(0,2*math.pi)
        native_corners=[Vector(p) for p in proto.bound_box]
        native_height=max(p.z for p in native_corners)-min(p.z for p in native_corners)
        assert native_height>0
        # Keep complete human-authored clump shapes. Only uniformly resize the
        # larger library-02 plants to the same short-grass height as library 01.
        normalization=min(1.,.14/native_height)
        s=rng.uniform(*scale_rng)*normalization
        prototype_measurements[proto.name]={'native_height':native_height,'uniform_normalization':normalization}
        for _ in range(16):
            root=scope['tile_world'](gx,gy,r,c,a,b)
            root.z=.001
            transform=Matrix.Translation(root)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in native_corners))))
            corners=[transform@Vector(p) for p in proto.bound_box]
            px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)<h-1.5:break
            a=min(.90,a+.03);b=min(.90,b+.03)
        assert max(y for x,y in px)<h-1.5,'Grass would clip'
        ob=bpy.data.objects.new('surface_grass',proto.data);ob.matrix_world=transform
        bpy.context.scene.collection.objects.link(ob);objects.append(ob)
        placements.append({'tile':[r,c],'root':[a,b],'root_z':root.z,'source':proto.name,
                           'uniform_scale':s,'rotation_z':angle,
                           'height_px':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    return objects
scope['scatter']=scatter_on_plane

def flat_review_render(sc):
    path=Path(sc.render.filepath);bpy.ops.render.render(write_still=True)
    ground=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('g') and o.name[1:].isdigit() and o.visible_camera]
    for ob in ground:ob.visible_camera=False
    masks=OUT/'grass_only';masks.mkdir(exist_ok=True)
    sc.render.filepath=str(masks/path.name);bpy.ops.render.render(write_still=True)
    for ob in ground:ob.visible_camera=True
    sc.render.filepath=str(path)
scope['flat_review_render']=flat_review_render
scope['main']()
inputs=[reference,ROOT/'tools/tile_land_macros_specs.json',
        *[ROOT/'assets_src'/f'{n}_4k'/f'{n}_4k.blend' for n in ('grass_medium_01','grass_medium_02','withered_grass')]]
recipe={'state':'PROPOSED','surface':'flat four-vertex plane, z=0 for every tile',
        'ground_normal_map':False,'grass_transform':'translation, Z rotation, uniform scale only',
        'clumps_per_tile':[3,4],'source_selection':selected,'placements':placements,
        'prototype_measurements':prototype_measurements,
        'ground_checks':ground_checks,'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        'native_projection':'30 degree orthographic camera; 64x32 ground diamond; native frame dimensions/pivots unchanged',
        'installation':'not installed'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('FLAT_GROUND_COMPLETE '+json.dumps({'frames':len(ground_checks),'placements':len(placements)}),flush=True)
