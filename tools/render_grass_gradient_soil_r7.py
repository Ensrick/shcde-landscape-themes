"""Render the established Earth soil material alone, on flat 4x4 macro tiles."""
from pathlib import Path
import json,hashlib,random,zlib
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_gradient_r7';OUT.mkdir(parents=True,exist_ok=True)
reference=ROOT/'tools/render_ground.py'
scope={'__file__':str(reference),'__name__':'soil_reference'}
exec(compile(reference.read_text(encoding='utf-8').rsplit('\nmain()',1)[0],str(reference),'exec'),scope)
assert scope['TYPE']=='earth'
sc,cam=scope['reset']();sc.render.image_settings.color_depth='8'
material=scope['ground_material']();bs=material.node_tree.nodes['Principled BSDF']
for link in list(bs.inputs['Normal'].links):material.node_tree.links.remove(link)
checks=[]
for gi,(key,n,pieces,kind) in enumerate(scope['groups'](),1):
    if n!=4:continue
    rng=random.Random(zlib.crc32(('earth:'+key).encode()))
    gx,gy=gi*23.7+rng.uniform(0,5),gi*11.3+rng.uniform(0,5)
    for offset,r,c in pieces:
        sid=305+offset;h=scope['SPECS'][str(sid)]['h']
        ground=scope['make_ground']('g'+str(sid),gx,gy,r,c,0.,material,sub=1)
        assert len(ground.data.vertices)==4 and all(v.co.z==0 for v in ground.data.vertices)
        sc.render.resolution_x=64*4;sc.render.resolution_y=h*4;cam.data.ortho_scale=64/scope['PPU']
        R=cam.rotation_euler.to_matrix();up=R@Vector((0,1,0));back=R@Vector((0,0,1))
        cam.location=scope['tile_world'](gx,gy,r,c,.5,.5)+up*((h/2-16)/scope['PPU'])+back*50
        path=OUT/f'soil_raw/{sid}.png';path.parent.mkdir(parents=True,exist_ok=True)
        sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        checks.append({'id':sid,'vertices':4,'height':0.,'origin':[gx,gy],'cell':[r,c]})
        bpy.data.objects.remove(ground,do_unlink=True)
inputs=[reference,Path(__file__),ROOT/'tools/tile_land_macros_specs.json',ROOT/'assets_src/withered_grass_4k/withered_grass_4k.blend']
inputs+=list((ROOT/'assets_src/withered_grass_4k/textures').glob('*'))
(OUT/'soil_recipe.json').write_text(json.dumps({'state':'PROPOSED','complete':True,'frames':checks,
    'flat':True,'normal_map':False,'grass_present':False,'source_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs if p.is_file()}},indent=2),encoding='utf-8')
print('GRADIENT_SOIL_COMPLETE',flush=True)
