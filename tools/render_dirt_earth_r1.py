"""Headless Cycles bare dirt ground, appended from the author's Dirt blend.

blender -b --factory-startup -P tools/render_dirt_earth_r1.py -- --type earth --samples 32
Two lighting looks, 152 flat tiles each; source material/images preserved.
"""
from pathlib import Path
import json,hashlib,random,zlib,math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/dirt_earth_r1';OUT.mkdir(parents=True,exist_ok=True)
ref=ROOT/'tools/render_ground.py';scope={'__file__':str(ref),'__name__':'dirt_reference'}
exec(compile(ref.read_text().rsplit('\nmain()',1)[0],str(ref),'exec'),scope)
sc,cam=scope['reset']();sc.render.image_settings.color_depth='8'
source=ROOT/'assets_src/dirt_4k/dirt_4k.blend'
before=set(i.name for i in bpy.data.images)
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    names=list(src.materials);dst.materials=names.copy()
scope['abs_images'](str(source.parent),before)
materials=[m for m in dst.materials if m and m.use_nodes]
mat=next(m for m in materials if any(n.type=='TEX_IMAGE' and n.image and 'dirt_diff' in n.image.name for n in m.node_tree.nodes))
nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
# Texture coordinates are continuous in world space, rather than restarted
# for every piece. A1m visual repeat gives singles and macro pieces matching
# boundaries. The source photograph describes2m; this is an explicit art scale.
geo=nt.nodes.new('ShaderNodeNewGeometry');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1.
nt.links.new(geo.outputs['Position'],scale.inputs[0])
for n in nt.nodes:
    if n.type=='TEX_IMAGE':nt.links.new(scale.outputs['Vector'],n.inputs['Vector'])
    if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.3
for n in nt.nodes:
    if n.type=='OUTPUT_MATERIAL':
        for link in list(n.inputs['Displacement'].links):nt.links.remove(link)
bs.inputs['Specular IOR Level'].default_value=.18
looks={'source_light':{'sun':.9,'sky':1.4,'sky_rgb':[.62,.68,.78]},
       'sun_soaked':{'sun':1.8,'sky':1.65,'sky_rgb':[.78,.75,.68]}}
checks=[]
for look,settings in looks.items():
    bpy.data.lights['sun'].energy=settings['sun']
    bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(*settings['sky_rgb'],1.);bg.inputs[1].default_value=settings['sky']
    for gi,(key,n,pieces,kind) in enumerate(scope['groups'](),1):
        gx=gi*24.;gy=gi*12.
        for off,r,c in pieces:
            sid=305+off;ground=scope['make_ground']('dirt_'+str(sid),gx,gy,r,c,0.,mat,sub=1)
            assert len(ground.data.vertices)==4 and all(v.co.z==0 for v in ground.data.vertices)
            uv=ground.data.uv_layers.new(name='Dirt world coordinates')
            for loop in ground.data.loops:
                co=ground.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(co.x,co.y)
            sc.render.resolution_x=64*4;sc.render.resolution_y=32*4;cam.data.ortho_scale=64/scope['PPU']
            rot=cam.rotation_euler.to_matrix();up=rot@Vector((0,1,0));back=rot@Vector((0,0,1))
            cam.location=scope['tile_world'](gx,gy,r,c,.5,.5)+back*50
            path=OUT/f'raw/{look}/{sid:04d}.png';path.parent.mkdir(parents=True,exist_ok=True)
            sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            checks.append({'look':look,'id':sid,'group':key,'origin':[gx,gy],'cell':[r,c],'vertices':4,'geometry_z':0.})
            bpy.data.objects.remove(ground,do_unlink=True)
    ground=scope['make_ground']('continuous_dirt_master',0.,0.,0,0,0.,mat,sub=1)
    ground.scale=(8.,8.,1.)
    uv=ground.data.uv_layers.new(name='Dirt world coordinates')
    for loop in ground.data.loops:
        co=ground.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(co.x*8.,co.y*8.)
    sc.render.resolution_x=512*4;sc.render.resolution_y=256*4;cam.data.ortho_scale=512/scope['PPU']
    cam.location=scope['tile_world'](0.,0.,0,0,4.,4.)+back*50
    sc.render.filepath=str(OUT/f'raw/{look}/continuous_master.png');bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ground,do_unlink=True)
    print('DIRT_LOOK_COMPLETE '+look,flush=True)
inputs=[source,Path(__file__),ref]+list((source.parent/'textures').glob('*'))
manifest={'state':'PROPOSED','installed':False,'material':mat.name,'source_materials':names,'grass_objects':0,
          'displacement':False,'normal_map_strength':.3,'texture_source_width_metres':2,'texture_visual_repeat_metres':1,'camera_elevation_degrees':30,
          'projection':'orthographic 2:1','samples':sc.cycles.samples,'looks':looks,'frames':checks,
          'inputs':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
(OUT/'render_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('DIRT_EARTH_COMPLETE',flush=True)
