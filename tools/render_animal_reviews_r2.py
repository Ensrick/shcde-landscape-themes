"""Fixed material/light review of actual saved animal scenes; no production atlases."""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['wolf','deer','stag'],required=True);p.add_argument('--scene');p.add_argument('--pilot',action='store_true');p.add_argument('--clips',nargs='+');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
iswolf=args.animal=='wolf'
scene=ROOT/(args.scene or ('work/wolf_native_r5/wolf_native_r5.blend' if iswolf else 'work/deer_demo_fit_r1/'+args.animal+'_fit_r1.blend'))
OUT=scene.parent/('render_'+scene.stem);OUT.mkdir(parents=True,exist_ok=True)
files=[Path(__file__),ROOT/('assets_src/wolf_demo_r1/WOLF_DEMO.fbx' if iswolf else 'assets_src/deer_demo_r1/DEER_DEMO.fbx')]
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False);sc=bpy.context.scene
rig=bpy.data.objects['RealisticWolf_TARGET' if iswolf else 'RealisticDeer_TARGET'];body=bpy.data.objects['RealisticWolf_MESH' if iswolf else 'RealisticDeer_BODY'];root=bpy.data.objects['CONTACT_ROOT']
def action(obj,a):
 obj.animation_data_create();obj.animation_data.use_nla=False;obj.animation_data.action=a
 if a and a.slots:obj.animation_data.action_slot=a.slots[0]
scale=bpy.data.objects.new('REVIEW_SCALE_ONLY',None);sc.collection.objects.link(scale)
for o in list(bpy.data.objects):
 if o!=scale and not o.parent:o.parent=scale
scale.scale=((.594 if iswolf else .77),)*3
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
 try:
  prefs.compute_device_type=typ;prefs.get_devices()
  if any(d.type==typ for d in prefs.devices):
   for d in prefs.devices:d.use=d.type==typ
   sc.cycles.device='GPU';break
 except Exception:pass
sc.render.resolution_x=512;sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
w=bpy.data.worlds.new('review_fill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
sun=bpy.data.lights.new('review_sun','SUN');sun.energy=2.5;sun.angle=math.radians(10);o=bpy.data.objects.new('review_sun',sun);sc.collection.objects.link(o);o.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.is_shadow_catcher=True;bpy.context.object.name='ReviewFloor'
camdata=bpy.data.cameras.new('review_camera');cam=bpy.data.objects.new('review_camera',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=2.3 if iswolf else 3.4
clips=args.clips or (['LieDown','LyingIdle','Rise','ArrowDeath','DeathComplete'] if iswolf else ['Idle','Idle_2','Walk','Gallop','Eating','Death'])
rows=[]
for clip in clips:
 a=bpy.data.actions.get('NATIVE_'+clip) or bpy.data.actions['QT_TRANSFER_'+clip]
 action(rig,a);action(root,bpy.data.actions['GROUND_'+clip])
 for obj,prefix in [('Chest_Arrow','ARROW_'),('Corpse_Pool','POOL_')]:
  if obj in bpy.data.objects:
   prop=bpy.data.objects[obj];pa=bpy.data.actions.get(prefix+clip);action(prop,pa)
   if pa is None:prop.hide_render=True
 first,last=a.frame_range;duration=(last-first)/30
 frames=sorted(set([first,first+(last-first)*.25,first+(last-first)*.5,first+(last-first)*.75,last])) if args.pilot else list(range(int(first),int(last)+1))
 for az in ([45,135,225,315] if args.pilot else [45,225]):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));target=Vector((0,-.1,.35 if iswolf else .75));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
  for i,f in enumerate(frames):
   sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   pts=[]
   for ob in [body]+[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Deer_Antler')]:
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());pts.extend([ev.matrix_world@v.co for v in ev.data.vertices])
   projected=[world_to_camera_view(sc,cam,v) for v in pts];assert all(.005<v.x<.995 and .005<v.y<.995 for v in projected),(clip,f,az,'crop')
   path=OUT/f'{clip.lower()}_a{az}_{i:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
   rows.append({'clip':clip,'azimuth':az,'frame':float(f),'phase':i,'count':len(frames),'duration':duration,'image':path.relative_to(ROOT).as_posix(),'min_z':min(p.z for p in pts)})
  print('ANIMAL_REVIEW',args.animal,clip,az,len(frames),flush=True)
(OUT/('pilot.json' if args.pilot else 'manifest.json')).write_bytes((json.dumps({'status':'PROPOSED material review; not game export','scene':scene.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(scene.read_bytes()).hexdigest(),'provenance':gate,'animal':args.animal,'camera_elevation':30,'scale':scale.scale.x,'ortho_scale':camdata.ortho_scale,'frames':rows},indent=2)+'\n').encode())
