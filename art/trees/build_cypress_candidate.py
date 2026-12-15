"""Restore supplied Cypress FBX/maps and build four ages. Headless Blender 4.4."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--variant',type=int,choices=(1,2,3),required=True)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
source=next((HERE/'_work/cypress').glob('*.FBX'))
assert hashlib.sha256(source.read_bytes()).hexdigest()=='53f3feb2e8b0802ceb72ed1df244d94e7f9494382155432f78f3cb66d6b9c7a0'
names={1:'Italian-Cypress_High2',2:'Italian-Cypress_High3',3:'Mediterranean Cypress2'}
out=HERE/f'candidates/cypress{args.variant:02d}_base';out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=False)
selected=bpy.data.objects[names[args.variant]]
for obj in list(bpy.data.objects):
    if obj!=selected:bpy.data.objects.remove(obj,do_unlink=True)
selected.select_set(True);bpy.context.view_layer.objects.active=selected
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Built-in material separation preserves UVs and distinguishes bark from leaf cards.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
sources=[o for o in bpy.data.objects if o.type=='MESH']
maps=HERE/'_work/cypress/Map'
images={}
def texture(nodes,name,color=True):
    if name not in images:
        im=bpy.data.images.load(str(maps/name),check_existing=False)
        im.colorspace_settings.name='sRGB' if color else 'Non-Color'
        if max(im.size)>2048:
            k=2048/max(im.size);im.scale(round(im.size[0]*k),round(im.size[1]*k))
        im.pack();images[name]=im
    node=nodes.new('ShaderNodeTexImage');node.image=images[name];return node
def material(leaf):
    m=bpy.data.materials.new('CYPRESS_FOLIAGE' if leaf else 'CYPRESS_BARK');m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    prefix='Leave_Italian_CypressA' if leaf else 'Trunk_Italian_Cypress'
    l.new(texture(n,prefix+'.jpg').outputs['Color'],p.inputs['Base Color'])
    gloss=texture(n,prefix+'_Gloss.jpg',False);inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
    l.new(gloss.outputs['Color'],inv.inputs[1]);l.new(inv.outputs[0],p.inputs['Roughness'])
    normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.55
    l.new(texture(n,prefix+'_Normal.jpg',False).outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],p.inputs['Normal'])
    if leaf:
        l.new(texture(n,prefix+'_Opacity.jpg',False).outputs['Color'],p.inputs['Alpha'])
        p.inputs['Specular IOR Level'].default_value=.25
    m['role']='foliage' if leaf else 'bark';return m
barkmat=material(False);leafmat=material(True)
parts=[];leafindex=0
for obj in sources:
    leaf=not any('Trunk' in s.material.name for s in obj.material_slots if s.material)
    # After separation each part's used material determines its semantic role.
    used={obj.data.materials[p.material_index].name for p in obj.data.polygons}
    leaf=all('Trunk' not in name for name in used)
    mesh=obj.data.copy();mesh.materials.clear();mesh.materials.append(leafmat if leaf else barkmat)
    for p in mesh.polygons:p.material_index=0
    leafindex+=int(leaf);role=f'LEAVES_{leafindex:02d}' if leaf else 'TRUNK_BRANCHES'
    parts.append((role,mesh))
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
def coords(mesh):
    a=np.empty(len(mesh.vertices)*3,dtype=np.float32);mesh.vertices.foreach_get('co',a);return a.reshape(-1,3)
bp=coords(next(m for role,m in parts if role=='TRUNK_BRANCHES'))
bottom=float(bp[:,2].min());rootband=bp[bp[:,2]<bottom+.015]
root=np.array((np.median(rootband[:,0]),np.median(rootband[:,1]),bottom))
height=max(float(coords(m)[:,2].max()) for _,m in parts)-bottom
# Retain the pack's relative mature heights and silhouettes (not six identical trees).
stages={'sapling':(.38,.42,.075),'young':(.60,.62,.085),'medium':(.8,.82,.095),'mature':(1.,1.,.105)}
sc=bpy.context.scene;measurements={}
for stage,(h,w,wind) in stages.items():
    col=bpy.data.collections.new('CYPRESS_'+stage.upper());sc.collection.children.link(col)
    anchor=bpy.data.objects.new(stage+'_ROOT_GROUND',None);col.objects.link(anchor)
    count=0
    for role,base in parts:
        mesh=base.copy();a=coords(mesh)-root;a[:,:2]*=w;a[:,2]*=h
        mesh.vertices.foreach_set('co',a.astype(np.float32).ravel());mesh.update()
        obj=bpy.data.objects.new(stage+'_'+role,mesh);col.objects.link(obj);obj.parent=anchor
        obj['growth_stage']=stage;obj['role']=role;obj['source_object']=names[args.variant]
        obj.shape_key_add(name='Basis');key=obj.shape_key_add(name='WIND_EXCURSION')
        weight=np.clip((a[:,2]/(height*h)-.1)/.9,0,1)**2;b=a.copy()
        b[:,0]+=wind*weight;b[:,1]+=.35*wind*weight;b[:,2]-=.045*wind*weight
        key.data.foreach_set('co',b.astype(np.float32).ravel());key.slider_min=-1;key.slider_max=1
        key.value=-.6;key.keyframe_insert('value',frame=1);key.value=.6;key.keyframe_insert('value',frame=25)
        for fc in mesh.shape_keys.animation_data.action.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
        obj.hide_render=stage!='mature';obj.hide_set(stage!='mature');count+=len(mesh.polygons)
    measurements[stage]={'height_m':height*h,'polygons':count}
sc.world=bpy.data.worlds.new('Mediterranean_sky');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.62,.68,.78,1);bg.inputs[1].default_value=1.4
sun=bpy.data.lights.new('SUN_screen_upper_left','SUN');sun.energy=.9;sun.angle=math.radians(4)
so=bpy.data.objects.new(sun.name,sun);sc.collection.objects.link(so);so.rotation_euler=(math.radians(40),0,math.radians(-72))
cam=bpy.data.cameras.new('TREE_REVIEW_CAMERA');cam.type='ORTHO';cam.ortho_scale=11
co=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(co);sc.camera=co
co.rotation_euler=(math.radians(60),0,math.radians(45));co.location=Vector((0,0,height*.45))+co.rotation_euler.to_quaternion()@Vector((0,0,35))
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=32
sc.render.resolution_x=640;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.frame_start=1;sc.frame_end=25;sc.frame_set(13)
# Remove unused source meshes/images to avoid packing the whole download per variant.
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'growth_wind.blend'),compress=True)
(out/'manifest.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'variant':names[args.variant],'height_m':height,'stages':measurements,'textures':list(images),'materials':'source diffuse/normal/opacity; gloss inverted to roughness; no generated textures','juvenile_method':'nonuniform age scaling, denser low crown inherited from source; no botanical reconstruction'},indent=2),encoding='utf-8')
print('CYPRESS_BASE_READY',out,flush=True)
