"""Render original bear rest references before choosing an animal adaptation."""
from pathlib import Path
import bpy,json,hashlib,sys,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/animal_rest_source_r1';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
files=[Path(__file__),ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}})
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'work/animal_sources_r2/bear_raw.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');body=next(o for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups);rig.data.pose_position='POSE'
for o in bpy.data.objects:
 if o not in (rig,body):o.hide_render=True
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type!='CPU'
sc.cycles.device='GPU';sc.view_settings.view_transform='Standard';sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.film_transparent=True
sc.world=bpy.data.worlds.new('ReviewWorld');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.78,.86,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.75
sun=bpy.data.lights.new('ReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('ReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(math.radians(x) for x in (35,-20,-35))
bpy.ops.mesh.primitive_plane_add(size=200);plane=bpy.context.object;plane.is_shadow_catcher=True
camdata=bpy.data.cameras.new('ReviewCam');cam=bpy.data.objects.new('ReviewCam',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=3.8
names=['Trans_Stand_to_Lying','Lying_Idle_01','Lying_Breathing_01','Sitting_Idle_01']
rows=[]
for clip in names:
 a=next(a for a in bpy.data.actions if '|'+clip+'|' in a.name);rig.animation_data_create();rig.animation_data.use_nla=False;rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
 start,end=a.frame_range
 for az in (45,225):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=Vector((0,0,.6))+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
  for k in range(5):
   f=float(start+(end-start)*k/4);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());pts=[ev.matrix_world@v.co for v in ev.data.vertices]
   path=OUT/f'{clip.lower()}_a{az}_{k}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'clip':clip,'azimuth':az,'frame':f,'phase':k,'count':5,'image':path.relative_to(ROOT).as_posix(),'min_z':min(p.z for p in pts)})
(OUT/'pilot.json').write_bytes((json.dumps({'animal':'bear source','scene':'work/animal_sources_r2/bear_raw.blend','scene_sha256':hashlib.sha256((ROOT/'work/animal_sources_r2/bear_raw.blend').read_bytes()).hexdigest(),'provenance':gate,'frames':rows},indent=2)+'\n').encode())
print('SOURCE_REST_REVIEW',len(rows),flush=True)
