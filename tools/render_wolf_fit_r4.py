"""Fixed-camera offline rig-fit diagnostic; no production sprite export."""
from pathlib import Path
import sys,json,hashlib,math,argparse
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'work/wolf_demo_fit_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--scene',default='wolf_retarget_r4.blend');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=BASE/('render_'+Path(a.scene).stem);OUT.mkdir(exist_ok=True)
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__)]
gate=check({'input_sha256':{q.relative_to(ROOT).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in inputs}})
bpy.ops.wm.open_mainfile(filepath=str(BASE/a.scene),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=bpy.data.objects['RealisticWolf_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH']
rig.animation_data.use_nla=False
group=bpy.data.objects.new('REVIEW_SCALE_ONLY',None);sc.collection.objects.link(group)
for o in list(bpy.data.objects):
    if o!=group and not o.parent:o.parent=group
group.scale=(.594,)*3
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=typ;prefs.get_devices()
        if any(d.type==typ for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==typ
            sc.cycles.device='GPU';break
    except Exception:pass
sc.render.resolution_x=512;sc.render.resolution_y=512;sc.render.resolution_percentage=100
sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
w=bpy.data.worlds.new('review_fill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
sun=bpy.data.lights.new('review_key','SUN');sun.energy=2.5;sun.angle=math.radians(10)
ob=bpy.data.objects.new('review_key',sun);sc.collection.objects.link(ob);ob.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));floor=bpy.context.object;floor.name='review_shadow';floor.is_shadow_catcher=True
camdata=bpy.data.cameras.new('review_camera');cam=bpy.data.objects.new('review_camera',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=2.3
rows=[]
for clip in (['Idle','Walk'] if a.pilot else ['Idle','Walk','Gallop','Attack','Eating','Death']):
    action=bpy.data.actions['QT_TRANSFER_'+clip];rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    bpy.data.objects['CONTACT_ROOT'].animation_data.action=bpy.data.actions['GROUND_'+clip]
    start,end=map(float,action.frame_range);duration=(end-start)/30
    count=1 if a.pilot else max(8,min(121,round(duration*30)+1))
    for az in ((45,135,225,315) if a.pilot else (45,225)):
        cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=Vector((0,-.1,.35))+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
        for i in range(count):
            frame=start+(end-start)*i/max(1,count-1);sc.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update()
            ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());points=[ev.matrix_world@v.co for v in ev.data.vertices]
            assert all(math.isfinite(x) for p in points for x in p)
            projected=[world_to_camera_view(sc,cam,v) for v in points]
            assert all(.015<v.x<.985 and .015<v.y<.985 for v in projected),(clip,az,frame,'crop')
            path=OUT/f'{clip.lower()}_a{az}_{i:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            rows.append({'clip':clip,'azimuth':az,'frame':frame,'phase':i,'count':count,'duration':duration,'min_z':min(p.z for p in points),'image':path.relative_to(ROOT).as_posix()})
        print('WOLF_RENDER',clip,az,count,flush=True)
record={'status':'PROPOSED IK plus bounded root contact; author review pending','scene':a.scene,'scene_sha256':hashlib.sha256((BASE/a.scene).read_bytes()).hexdigest(),
    'provenance':gate,'camera_elevation':30,'ortho_scale':2.3,'uniform_scale':.594,'frames':rows}
(OUT/('pilot.json' if a.pilot else 'manifest.json')).write_bytes((json.dumps(record,indent=2)+'\n').encode())
