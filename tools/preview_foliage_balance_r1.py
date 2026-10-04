"""Lower actual tree illumination, preserve materials/geometry; headless review."""
from pathlib import Path
import json, hashlib, math
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/palette_balance_r1/trees'; OUT.mkdir(parents=True,exist_ok=True)
records={}
def material_digest():
    data=[]
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nodes=[]
        for n in m.node_tree.nodes:
            inputs=[]
            for s in n.inputs:
                if not hasattr(s,'default_value'): continue
                v=s.default_value
                try: v=list(v)
                except TypeError: pass
                inputs.append((s.name,v))
            nodes.append((n.name,n.bl_idname,inputs))
        data.append((m.name,nodes,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links]))
    return hashlib.sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()
for tree in ('pine02','cypress01','cypress03'):
    source=ROOT/f'art/trees/candidates/forest_r7/{tree}/lifecycle.blend'
    manifest=json.loads(source.with_name('manifest.json').read_text())
    digest=hashlib.sha256(source.read_bytes()).hexdigest(); assert digest==manifest['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    for ob in bpy.data.objects:
        if ob.type=='MESH':
            ob.hide_render=not(ob.get('growth_stage')=='mature' and ob.get('tree_mode')=='standing')
            ob.hide_set(ob.hide_render)
    sc.frame_set(13)
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.render.threads_mode='FIXED';sc.render.threads=2
    sc.render.use_persistent_data=True;sc.cycles.samples=24
    sc.cycles.use_animated_seed=False;sc.cycles.seed=0
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.render.resolution_x=512;sc.render.resolution_y=600;sc.render.resolution_percentage=100
    sc.camera.data.type='ORTHO';sc.camera.data.sensor_fit='HORIZONTAL'
    sc.camera.data.ortho_scale=512/(2048/45.25)
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.use_nodes=False
    material_before=material_digest(); gain=.88 if tree.startswith('pine') else .72
    for version in ('current','proposed'):
        if version=='proposed':
            for ob in bpy.data.objects:
                if ob.type=='LIGHT': ob.data.energy*=gain
            for n in sc.world.node_tree.nodes:
                if n.type=='BACKGROUND': n.inputs['Strength'].default_value*=gain
        for az in (45,225):
            sc.camera.rotation_euler=(math.radians(60),0,math.radians(az))
            sc.camera.location=Vector((0,0,4))+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,35))
            sc.render.filepath=str(OUT/f'{tree}_{version}_a{az}.png')
            bpy.ops.render.render(write_still=True)
        assert material_digest()==material_before,'A material changed'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    records[tree]={'source':str(source.relative_to(ROOT)),'source_sha256':digest,'light_energy_gain':gain,'materials_unchanged':True}
    (OUT/'recipe.json').write_text(json.dumps({'state':'PROPOSED','installed':False,'sources':records,'angles':[45,225],'frame':13,'samples':24},indent=2),encoding='utf-8')
    print('TREE_BALANCE_RENDERED '+tree,flush=True)
print('FOLIAGE_BALANCE_COMPLETE',flush=True)
