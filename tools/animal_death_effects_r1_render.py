"""Reopen/audit death effect candidates and render complete two-view reviews."""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse,ast
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animals',nargs='+',default=['wolf','deer','stag','bear','boar']);p.add_argument('--pilot',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=ROOT/'work/animal_death_effects_r1';prep=json.loads((base/'prepare.json').read_text(encoding='utf-8'))
helper=ROOT/'tools/animal_death_effects_r1_prepare.py'
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in [Path(__file__),helper]}})
# Extract pure protection utilities, avoiding the builder's top-level scene writes.
tree=ast.parse(helper.read_text(encoding='utf-8'));pure=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]);exec(compile(pure,str(helper),'exec'))
for rec in prep['animals']:
 animal=rec['animal']
 if animal not in args.animals:continue
 src=ROOT/rec['scene'];assert sha(src)==rec['scene_sha256'];assert sha(ROOT/rec['source_scene'])==rec['source_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[rec['rig']];root=bpy.data.objects['CONTACT_ROOT'];arrow=bpy.data.objects['DEFX_Arrow'];blood=bpy.data.objects['DEFX_Blood']
 assert geometry(rec['original_objects'])==rec['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in rec['original_actions'].items())
 assert tracks(bpy.data.actions[rec['body_action']])==rec['body_action_sha256']
 action(rig,bpy.data.actions[rec['body_action']]);action(root,bpy.data.actions[rec['ground_action']]);action(blood,bpy.data.actions['DEFX_BLOOD_GROW'])
 parts=[bpy.data.objects[n] for n in rec['visible_body_parts']]
 for o in bpy.data.objects:
  if o.type=='LIGHT':o.hide_render=True
 sc.render.engine='BLENDER_EEVEE';sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=sc.render.resolution_y=384;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 if hasattr(sc,'eevee') and hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=16
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 w=bpy.data.worlds.new('DEFX_ReviewFill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
 sun=bpy.data.lights.new('DEFX_ReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('DEFX_ReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
 fill=bpy.data.lights.new('DEFX_ReviewArea','AREA');fill.energy=600;fill.shape='DISK';fill.size=8;fo=bpy.data.objects.new('DEFX_ReviewArea',fill);sc.collection.objects.link(fo);fo.location=(0,-3,6);fo.rotation_euler=(Vector((0,0,.4))-fo.location).to_track_quat('-Z','Y').to_euler()
 data=bpy.data.cameras.new('DEFX_Camera');cam=bpy.data.objects.new('DEFX_Camera',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO'
 def points(objects):
  clouds=[];dg=bpy.context.evaluated_depsgraph_get()
  for o in objects:
   ev=o.evaluated_get(dg);v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world);clouds.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
  return np.concatenate(clouds)
 # Quarter-frame audit across the complete original action, including rigid prop.
 floor_rows=[];clouds=[];first,last=rec['first'],rec['last']
 for j in range((last-first)*4+1):
  f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();body=points(parts);ap=points([arrow]);bp=points([blood]);floor_rows.append({'frame':f,'body_min_z':float(body[:,2].min()),'arrow_min_z':float(ap[:,2].min()),'blood_min_z':float(bp[:,2].min()),'blood_scale':blood.scale.x})
  assert min(body[:,2].min(),ap[:,2].min(),bp[:,2].min())>=-.0041,(animal,f,'floor',floor_rows[-1])
  clouds.append(np.concatenate([body,ap,bp]))
 cloud=np.concatenate(clouds);lo=cloud.min(axis=0);hi=cloud.max(axis=0);target=Vector((lo+hi)/2);data.ortho_scale=float(np.max(hi-lo)*2.5)
 extent=0
 for az in (45,135,225,315):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update();zero=np.array(world_to_camera_view(sc,cam,Vector((0,0,0))))[:2];basis=np.array([np.array(world_to_camera_view(sc,cam,Vector(v)))[:2]-zero for v in ((1,0,0),(0,1,0),(0,0,1))]);uv=cloud@basis+zero;extent=max(extent,float(np.abs(uv-.5).max()))
 data.ortho_scale*=extent/.45
 bank=base/('render_'+animal+('_pilot' if args.pilot else '_full'));assert not bank.exists();bank.mkdir()
 step=2 if animal=='boar' else 1;frames=[first+(last-first)*u for u in (0,.25,.5,.75,1)] if args.pilot else list(range(first,last+1,step))
 if frames[-1]!=last:frames.append(last)
 rows=[];views=(45,135,225,315) if args.pilot else (45,225)
 for variant in ('Death','ArrowDeath'):
  arrow.hide_render=variant!='ArrowDeath';blood.hide_render=False
  for az in views:
   cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
   for k,f in enumerate(frames):
    sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();visible=parts+[blood]+([arrow] if variant=='ArrowDeath' else []);pts=points(visible)
    zero=np.array(world_to_camera_view(sc,cam,Vector((0,0,0))))[:2];basis=np.array([np.array(world_to_camera_view(sc,cam,Vector(v)))[:2]-zero for v in ((1,0,0),(0,1,0),(0,0,1))]);uv=pts@basis+zero
    assert np.all(uv>.005) and np.all(uv<.995),(animal,variant,az,f,'crop')
    path=bank/f'{variant.lower()}_a{az}_{k:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'clip':variant,'azimuth':az,'frame':float(f),'phase':k,'count':len(frames),'image':path.relative_to(ROOT).as_posix()})
   print('DEATH_REVIEW_RENDERED',animal,variant,az,len(frames),flush=True)
 # Matched bear standing first death pose comparison, identical camera/light/geometry.
 comparisons=[]
 if animal=='bear':
  arrow.hide_render=True;blood.hide_render=True;sc.frame_set(first);bpy.context.view_layer.update()
  for az in (45,225):
   cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
   for state,factor in [('Current',0),('DarkerBrown',1)]:
    for m in bpy.data.materials:
     if m.use_nodes and 'DEFX_DarkBrown' in m.node_tree.nodes:m.node_tree.nodes['DEFX_DarkBrown'].inputs[0].default_value=factor
    path=bank/f'bear_{state.lower()}_a{az}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);comparisons.append({'state':state,'azimuth':az,'image':path.relative_to(ROOT).as_posix()})
 manifest={'animal':animal,'status':'PROPOSED offline effects/material review; not exported or installed','scene':rec['scene'],'scene_sha256':sha(src),'pilot':args.pilot,'source_fps':rec['fps'],'review_fps':30,'source_frame_step':step,'resolution':384,'camera_elevation':30,'ortho_scale':data.ortho_scale,'camera_target':list(target),'body_motion_identical_both_routes':True,'original_geometry_actions_reopened_unchanged':True,'floor_quarter_frame_checks':floor_rows,'frames':rows,'comparisons':comparisons,'provenance':gate}
 (bank/'manifest.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
