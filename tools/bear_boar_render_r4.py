"""Native full rest render or separate four-angle pilot; never export sprites."""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['bear','boar'],required=True);p.add_argument('--pilot',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
files=[Path(__file__)]+list((ROOT/('assets_src/bear_wildmesh_r1' if args.animal=='bear' else 'assets_src/boar_personal_review_r1')).iterdir())
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
if args.animal=='boar':
 intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text(encoding='utf-8'));assert intake['permitted_intended_use'].startswith('Local personal') and intake['release_block']
src=ROOT/'work/bear_boar_r1'/(args.animal+'_rest_r1.blend');out=src.parent/('render_'+args.animal+'_r4'+('_pilot' if args.pilot else '_full'));out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');meshes=[o for o in bpy.data.objects if o.type=='MESH'];root=bpy.data.objects['CONTACT_ROOT']
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
sc.render.engine='BLENDER_EEVEE';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=2
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ['OPTIX','CUDA']:
 try:
  prefs.compute_device_type=typ;prefs.get_devices()
  if any(d.type==typ for d in prefs.devices):
   for d in prefs.devices:d.use=d.type==typ
   sc.cycles.device='GPU';break
 except Exception:pass
sc.render.resolution_x=sc.render.resolution_y=384;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
world=bpy.data.worlds.new('ReviewFill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=world
sun=bpy.data.lights.new('ReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('ReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.hide_render=True;bpy.context.object.name='ReviewFloor'
fill=bpy.data.lights.new('ReviewAreaFill','AREA');fill.energy=600;fill.shape='DISK';fill.size=8;fo=bpy.data.objects.new('ReviewAreaFill',fill);sc.collection.objects.link(fo);fo.location=(0,-3,6);fo.rotation_euler=(Vector((0,0,.4))-fo.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('ReviewCamera');cam=bpy.data.objects.new('ReviewCamera',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO';data.ortho_scale=4.4 if args.animal=='bear' else 2.4
target=Vector((0,-.15,.8 if args.animal=='bear' else .42));rows=[]
for clip in ['LieDown','LyingIdle','Rise']:
 a=bpy.data.actions['NATIVE_'+clip];action(rig,a);action(root,bpy.data.actions['GROUND_'+clip]);first,last=map(round,a.frame_range)
 frames=[first+(last-first)*u for u in [0,.25,.5,.75,1]] if args.pilot else list(range(first,last+1,2 if args.animal=='boar' else 1))
 for az in ([45,135,225,315] if args.pilot else [45,225]):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
  for k,f in enumerate(frames):
   sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();points=[]
   for o in meshes:
    ev=o.evaluated_get(dg);points.extend(ev.matrix_world@v.co for v in ev.data.vertices)
   assert all(.005<q.x<.995 and .005<q.y<.995 for q in [world_to_camera_view(sc,cam,v) for v in points]),(clip,f,az,'Crop')
   path=out/f'{clip.lower()}_a{az}_{k:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
   rows.append({'clip':clip,'azimuth':az,'frame':float(f),'phase':k,'count':len(frames),'image':path.relative_to(ROOT).as_posix(),'min_z':min(p.z for p in points)})
  print('NATIVE_REST_RENDER',args.animal,clip,az,len(frames),flush=True)
(out/'manifest.json').write_bytes((json.dumps({'animal':args.animal,'status':'PROPOSED local review only; boar release blocked' if args.animal=='boar' else 'PROPOSED offline review','scene':src.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'fps':sc.render.fps/sc.render.fps_base,'review_fps':30,'source_frame_step':2 if args.animal=='boar' else 1,'renderer':'BLENDER_EEVEE','resolution':384,'floor_hidden_for_review':True,'area_fill_watts':600,'camera_elevation':30,'ortho_scale':data.ortho_scale,'pilot':args.pilot,'provenance':gate,'frames':rows},indent=2)+'\n').encode())
