"""Full source-frame two-angle cervid review, checked framing and source hashes."""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['deer','stag'],required=True);p.add_argument('--pilot',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);animal=args.animal
base=ROOT/'work/deer_leg_timing_r2'/animal/'candidate_v2';prep=json.loads((base/'all_clips.json').read_bytes());src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256']
out=base/('render_pilot' if args.pilot else 'render_full');assert not out.exists();out.mkdir()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT']
parts=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and (o.name=='RealisticDeer_BODY' or o.name.startswith('Deer_Antler'))]
arrow=bpy.data.objects['DEFX_Arrow'];blood=bpy.data.objects['DEFX_Blood']
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
for o in bpy.data.objects:
 if o.type in ('LIGHT','CAMERA') or o.name in ('Chest_Arrow','Corpse_Pool'):o.hide_render=True
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
 try:
  prefs.compute_device_type=typ;prefs.get_devices()
  if any(d.type==typ for d in prefs.devices):
   for d in prefs.devices:d.use=d.type==typ
   sc.cycles.device='GPU';break
 except Exception:pass
sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
w=bpy.data.worlds.new('CervidReviewFill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
sun=bpy.data.lights.new('CervidReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('CervidReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.is_shadow_catcher=True;bpy.context.object.name='CervidReviewFloor'
data=bpy.data.cameras.new('CervidReviewCamera');cam=bpy.data.objects.new('CervidReviewCamera',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO';data.ortho_scale=3.4/.77
target=Vector((0,-.13,.75/.77))
def points(obs):
 clouds=[]
 for o in obs:
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3,dtype=np.float64);ev.data.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world);clouds.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
 return np.concatenate(clouds)
rows=[];ranges=[]
for c in prep['clips']:
 if c['rest_preserved']:continue
 assign(rig,bpy.data.actions[c['action']]);assign(root,bpy.data.actions[c['ground']]);assign(blood,bpy.data.actions['DEFX_BLOOD_GROW'])
 arrow.hide_render=not c['arrow'];blood.hide_render=not c['blood'];obs=parts+([blood] if c['blood'] else [])+([arrow] if c['arrow'] else [])
 first,last=map(round,c['range']);frames=sorted(set(round(first+(last-first)*u) for u in (0,.25,.5,.75,1))) if args.pilot else list(range(first,last+1))
 # Fit a fixed, complete-clip envelope; never resize each posed frame.
 clouds=[]
 for f in range(first,last+1):sc.frame_set(f);bpy.context.view_layer.update();clouds.append(points(obs))
 cloud=np.concatenate(clouds);lo=cloud.min(axis=0);hi=cloud.max(axis=0);ct=target.copy();ortho=3.4/.77
 for az in (45,225):
  rot=Vector((math.radians(60),0,math.radians(az))).to_tuple();cam.rotation_euler=rot;view=(cloud-np.array(ct))@np.array(cam.rotation_euler.to_matrix());ortho=max(ortho,float(np.abs(view[:,:2]).max())/.45)
 data.ortho_scale=ortho
 for az in (45,225):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=ct+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update()
  for f in frames:
   sc.frame_set(f);bpy.context.view_layer.update();view=(points(obs)-np.array(ct))@np.array(cam.rotation_euler.to_matrix());assert np.abs(view[:,:2]).max()<ortho*.495,(animal,c['clip'],f,az,'crop')
   path=out/f'{c["clip"].lower()}_a{az}_f{f:04d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'clip':c['clip'],'azimuth':az,'frame':f,'image':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
  print('CERVID_RENDER',animal,c['clip'],az,len(frames),flush=True)
 ranges.append({'clip':c['clip'],'first':first,'last':last,'rendered_samples':len(frames),'camera_ortho_scale':ortho,'camera_target':list(ct)})
(out/'manifest.json').write_bytes((json.dumps({'animal':animal,'scene':prep['scene'],'scene_sha256':sha(src),'provenance':gate,'pilot':args.pilot,'fps':30,'camera_elevation':30,'resolution':512,'ranges':ranges,'frames':rows},indent=2)+'\n').encode())
