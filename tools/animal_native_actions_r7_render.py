"""Complete human-authored animal action reviews; no sprite export."""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
from mathutils import Vector
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['bear','boar'],required=True);p.add_argument('--clips',nargs='+',required=True);p.add_argument('--batch',required=True);p.add_argument('--pilot',action='store_true');p.add_argument('--prepare',type=Path);args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[Path(__file__)]+list((ROOT/'assets_src/pig_quaternius_r1').iterdir())+list((ROOT/('assets_src/bear_wildmesh_r1' if args.animal=='bear' else 'assets_src/boar_personal_review_r1')).iterdir());gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
base=ROOT/'work/animal_native_actions_r2';prep=json.loads((args.prepare or (base/(args.animal+'_prepare.json'))).read_text());src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256']
if args.animal=='boar':
 intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text());assert intake['permitted_intended_use'].startswith('Local personal') and intake['release_block']
out=base/('render_'+args.animal+'_r7_'+args.batch+('_pilot' if args.pilot else '_full'));assert not out.exists(),'Never overwrite a render bank';out.mkdir(parents=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');meshes=[o for o in bpy.data.objects if o.type=='MESH'];root=bpy.data.objects['CONTACT_ROOT']
def action(o,name):
 a=bpy.data.actions[name];o.animation_data.action=a;o.animation_data.use_nla=False;o.animation_data.action_slot=a.slots[0]
sc.render.engine='BLENDER_EEVEE';sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=sc.render.resolution_y=384;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
world=bpy.data.worlds.new('ReviewFill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=world
sun=bpy.data.lights.new('ReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('ReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
fill=bpy.data.lights.new('ReviewAreaFill','AREA');fill.energy=600;fill.shape='DISK';fill.size=8;fo=bpy.data.objects.new('ReviewAreaFill',fill);sc.collection.objects.link(fo);fo.location=(0,-3,6);fo.rotation_euler=(Vector((0,0,.4))-fo.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('ReviewCamera');cam=bpy.data.objects.new('ReviewCamera',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO';data.ortho_scale=4.4 if args.animal=='bear' else 2.4;target=Vector((0,-.15,.8 if args.animal=='bear' else .42));rows=[];fits=[]
for clip in args.clips:
 rec=next(v for v in prep['clips'] if v['clip']==clip);action(rig,rec['review_action']);action(root,rec['ground_action']);first,last=rec['first'],rec['last'];step=2 if args.animal=='boar' else 1
 sc.frame_set(first);bpy.context.view_layer.update();hip=rig.pose.bones['RigPelvis' if args.animal=='bear' else 'Hips'];origin=rig.matrix_world@hip.head
 frames=[first+(last-first)*u for u in [0,.25,.5,.75,1]] if args.pilot else list(range(first,last+1,step))
 if not args.pilot and frames[-1]!=last:frames.append(last)
 data.ortho_scale=4.4 if args.animal=='bear' else 2.4
 original_scale=data.ortho_scale; extent=0; original_pass=True
 # Measure the entire action in all four reference directions before rendering.
 # Only review-camera framing changes. World travel and source curves remain exact.
 for f in range(first,last+1,step):
  sc.frame_set(f);bpy.context.view_layer.update();shift=(rig.matrix_world@hip.head)-origin;shift.z=0;follow=shift if clip in ('Walk','Run') else Vector((0,0,0));dg=bpy.context.evaluated_depsgraph_get();clouds=[]
  for o in meshes:
   ev=o.evaluated_get(dg);v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world);clouds.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
  cloud=np.concatenate(clouds)
  for az in (45,135,225,315):
   cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+follow+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update()
   zero=np.array(world_to_camera_view(sc,cam,Vector((0,0,0))))[:2];basis=np.array([np.array(world_to_camera_view(sc,cam,Vector(v)))[:2]-zero for v in ((1,0,0),(0,1,0),(0,0,1))]);uv=cloud@basis+zero;extent=max(extent,float(np.abs(uv-.5).max()));original_pass=original_pass and bool(np.all(uv>.005) and np.all(uv<.995))
 data.ortho_scale=original_scale*max(1,extent/.45)
 fits.append({'clip':clip,'baseline_ortho_scale':original_scale,'original_framing_pass_all_four_views':original_pass,'complete_action_fitted_ortho_scale':data.ortho_scale,'source_vertices_or_actions_changed':False})
 print('COMPLETE_ACTION_FRAMING',clip,fits[-1],flush=True)
 for az in ([45,135,225,315] if args.pilot else [45,225]):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
  for k,f in enumerate(frames):
   sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();shift=(rig.matrix_world@hip.head)-origin;shift.z=0;follow=shift if clip in ('Walk','Run') else Vector((0,0,0));cam.location=target+follow+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();points=[]
   for o in meshes:
    ev=o.evaluated_get(dg);points.extend(ev.matrix_world@v.co for v in ev.data.vertices)
   assert all(.005<q.x<.995 and .005<q.y<.995 for q in [world_to_camera_view(sc,cam,v) for v in points]),(clip,f,az,'Crop')
   minimum=min(v.z for v in points);assert minimum>=.0018,(clip,f,'Floor',minimum)
   path=out/f'{clip.lower()}_a{az}_{k:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
   rows.append({'clip':clip,'source_action':rec['source_action'],'azimuth':az,'frame':float(f),'phase':k,'count':len(frames),'image':path.relative_to(ROOT).as_posix(),'min_z':minimum,'review_camera_xy_follow':list(follow),'native_hip_world':list(rig.matrix_world@hip.head)})
  print('NATIVE_ACTION_RENDERED',args.animal,clip,az,len(frames),flush=True)
(out/'manifest.json').write_bytes((json.dumps({'animal':args.animal,'status':'PROPOSED exact human-authored native action review; no game install','scene':prep['scene'],'scene_sha256':sha(src),'source_fps':sc.render.fps/sc.render.fps_base,'review_fps':30,'source_frame_step':step,'renderer':'BLENDER_EEVEE','resolution':384,'camera_elevation':30,'ortho_scale':data.ortho_scale,'complete_action_framing':fits,'review_camera_follow':'horizontal native pelvis displacement for Walk/Run only; original curves/world motion unchanged','pilot':args.pilot,'provenance':gate,'frames':rows,'boar_public_release':'BLOCKED'},indent=2)+'\n').encode())
