"""Quaternius death ground-contact review; intact source poses plus whole-model lift.

Review only, not a native atlas. Geometry/rig/keys remain unedited. Uniform scale
and root recentering are recorded separately from human-authored source motion.
"""
from pathlib import Path
import sys,json,hashlib,math,argparse
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/animals_r1/review_grounded_death_r2';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
src=[ROOT/f'assets_src/animals_quaternius/{n}.fbx' for n in ('Deer','Stag','Wolf')]
gate=check({'input_sha256':{q.relative_to(ROOT).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in src}})
results=[]
for name,scale in [('Deer',.32),('Stag',.32),('Wolf',.285)]:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f'work/animals_r1/{name.lower()}_source.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');mesh=next(o for o in bpy.data.objects if o.type=='MESH')
    actions={q.name.split('|')[-1]:q for q in bpy.data.actions if q.name.count('|')==1}
    assert all(k in actions for k in ('Idle','Walk','Gallop','Death','Eating'))
    # FBX donor diffuse alpha is 1, but Blender5.2's imported Principled alpha
    # is 0. Keep the raw source scene; restore its stated opaque material intent
    # only in the review. No alpha textures exist in this source pack.
    for mat in mesh.data.materials:
        node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        assert mat.diffuse_color[3]==1 and not node.inputs['Alpha'].is_linked
        node.inputs['Alpha'].default_value=1
    rig.animation_data.use_nla=False
    group=bpy.data.objects.new('Animal_WORLD_SCALE',None);sc.collection.objects.link(group)
    for o in list(bpy.data.objects):
        if o!=group and not o.parent:o.parent=group
    group.scale=(scale,)*3
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False
    sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX','CUDA','HIP'):
        try:
            prefs.compute_device_type=typ;prefs.get_devices()
            if any(d.type==typ for d in prefs.devices):
                for d in prefs.devices:d.use=d.type==typ
                sc.cycles.device='GPU';break
        except Exception:pass
    sc.render.resolution_x=512;sc.render.resolution_y=512;sc.render.resolution_percentage=100
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
    world=bpy.data.worlds.new('Animal_review_world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=world
    sun=bpy.data.lights.new('Sprite_key','SUN');sun.energy=2.5;sun.angle=math.radians(10)
    lamp=bpy.data.objects.new('Sprite_key',sun);sc.collection.objects.link(lamp);lamp.rotation_euler=(math.radians(35),math.radians(-20),math.radians(-35))
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));ground=bpy.context.object;ground.name='shadow_catcher';ground.is_shadow_catcher=True
    mat=bpy.data.materials.new('shadow_ground');mat.diffuse_color=(.5,.47,.39,1);ground.data.materials.append(mat)
    camera=bpy.data.cameras.new('Sprite_camera');cam=bpy.data.objects.new('Sprite_camera',camera);sc.collection.objects.link(cam);sc.camera=cam;camera.type='ORTHO';camera.ortho_scale=4.5
    anims=['Death']
    if a.pilot:anims=['Idle']
    for clip in anims:
        action=actions[clip];rig.animation_data.action=action
        if len(action.slots):rig.animation_data.action_slot=action.slots[0]
        start,end=map(float,action.frame_range);duration=(end-start)/30.
        count=1 if a.pilot else max(8,min(36,round(duration*12)))
        # Complete original clip, including death's final settled frame.
        poses=[start+(end-start)*k/max(1,count-1) for k in range(count)]
        for az in ((45,135,225,315) if a.pilot else (45,225)):
            cam.rotation_euler=(math.radians(60),0,math.radians(az));target=Vector((0,0,.7));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
            for i,frame in enumerate(poses):
                group.location.z=0
                sc.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get();ev=mesh.evaluated_get(dg);points=[ev.matrix_world@v.co for v in ev.data.vertices]
                assert points and all(math.isfinite(v) for p in points for v in p)
                raw_min=min(v.z for v in points);lift=max(0,-.004-raw_min)
                assert lift<.25,'Unbounded source death penetration'
                group.location.z=lift;bpy.context.view_layer.update()
                ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());points=[ev.matrix_world@v.co for v in ev.data.vertices]
                assert min(v.z for v in points)>=-.00401,'Death ground-contact gate'
                projected=[world_to_camera_view(sc,cam,v) for v in points]
                assert all(.04<v.x<.96 and .04<v.y<.96 for v in projected),'Animal clips camera envelope'
                path=OUT/f'{name.lower()}_{clip.lower()}_a{az}_{i:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
                results.append({'species':name.lower(),'clip':clip,'azimuth':az,'source_frame':frame,'phase':i,'count':count,'duration':duration,'uniform_scale':scale,'world_root_lift':lift,'uncorrected_min_z':raw_min,'min_z':min(v.z for v in points),'image':path.relative_to(ROOT).as_posix()})
            print('ANIMAL_CLIP',name,clip,az,count,flush=True)
record={'status':'PROPOSED source-motion review, not native sprite atlas','renderer':'Cycles','camera_elevation_degrees':30,'pixel_per_m_native_reference':45.25,'review_pixel_per_m':512/4.5,'original_geometry_and_keys_unchanged':True,'provenance':gate,'frames':results}
record['ground_contact']='Death-only whole-model Z lift max(0,-0.004-source_min_z); original meshes, rigs, local poses and keys untouched.'
record['material_import_correction']='Donor diffuse alpha1; imported Principled alpha0 restored to1. Raw source scenes preserved.'
(OUT/('pilot.json' if a.pilot else 'manifest.json')).write_text(json.dumps(record,indent=2)+'\n')
