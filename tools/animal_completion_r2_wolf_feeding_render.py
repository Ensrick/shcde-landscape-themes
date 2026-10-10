"""Actual complete source-frame wildlife review; bounded four-view framing.

New fawn/boar probes and current darker bear. No raster art editing or exports.
"""
from pathlib import Path
import sys,json,hashlib,math,argparse
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['fawn','boarattack','bear','wolffeeding'],required=True);p.add_argument('--pilot',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.animal=='wolffeeding':
 b=next(v for v in json.loads((ROOT/'work/animal_death_effects_r1/prepare.json').read_text(encoding='utf-8'))['animals'] if v['animal']=='wolf')
 prep={'scene':b['scene'],'scene_sha256':b['scene_sha256'],'rig':b['rig'],'parts':b['visible_body_parts'],'fps':30,'original_actions':b['original_actions'],'clips':[{'clip':'Eating','review_action':'QT_TRANSFER_Eating','ground_action':'GROUND_Eating','source_action':'QT_TRANSFER_Eating'}]}
elif args.animal=='bear':
 b=next(v for v in json.loads((ROOT/'work/animal_death_effects_r1/prepare.json').read_text(encoding='utf-8'))['animals'] if v['animal']=='bear')
 prep={'scene':b['scene'],'scene_sha256':b['scene_sha256'],'rig':b['rig'],'parts':b['visible_body_parts'],'fps':30,'original_actions':b['original_actions']}
 native=json.loads((ROOT/'work/animal_native_actions_r2/bear_prepare.json').read_text(encoding='utf-8'))
 prep['clips']=[dict(v) for v in native['clips'] if v['clip']!='DeathSource']
 prep['clips'] += [{'clip':n,'review_action':'NATIVE_'+n,'ground_action':'GROUND_'+n,'source_action':'Native approved '+n} for n in ('LieDown','LyingIdle','Rise')]
else:prep=json.loads((ROOT/('work/animal_completion_r2' if args.animal=='fawn' else 'work/animal_completion_r1')/args.animal/'prepare.json').read_text(encoding='utf-8'))
src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[prep['rig']];root=bpy.data.objects['CONTACT_ROOT'];parts=[bpy.data.objects[n] for n in prep['parts']]
def action(o,n):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=bpy.data.actions[n]
 if o.animation_data.action.slots:o.animation_data.action_slot=o.animation_data.action.slots[0]
for n in ('DEFX_Arrow','DEFX_Blood','Chest_Arrow','Corpse_Pool'):
 if n in bpy.data.objects:bpy.data.objects[n].hide_render=True
sc.render.engine='BLENDER_EEVEE';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=sc.render.resolution_y=288;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
if hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=16
for o in bpy.data.objects:
 if o.type=='LIGHT':o.hide_render=True
world=bpy.data.worlds.new('CompletionFill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=world
for name,kind,energy,pos in [('CompletionSun','SUN',2.5,None),('CompletionArea','AREA',600,(0,-3,6))]:
 d=bpy.data.lights.new(name,kind);d.energy=energy;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
 if kind=='SUN':d.angle=math.radians(10);o.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
 else:d.shape='DISK';d.size=8;o.location=pos;o.rotation_euler=(Vector((0,0,.4))-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('CompletionCamera');cam=bpy.data.objects.new('CompletionCamera',d);sc.collection.objects.link(cam);sc.camera=cam;d.type='ORTHO'
out=ROOT/('work/animal_completion_r2' if args.animal=='fawn' else 'work/animal_completion_r1')/args.animal/('render_pilot' if args.pilot else 'render_full');assert not out.exists();out.mkdir(parents=True)
clips=[dict(c) for c in prep['clips']]
if args.animal=='fawn':clips.append({**next(c for c in clips if c['clip']=='Death'),'clip':'ArrowDeath'})
def setup(c):
 action(rig,c['review_action']);action(root,c['ground_action']);a=bpy.data.actions[c['review_action']];c['first'],c['last']=map(round,a.frame_range)
 death=c['clip'] in ('Death','ArrowDeath');bpy.data.objects['DEFX_Arrow'].hide_render=c['clip']!='ArrowDeath';bpy.data.objects['DEFX_Blood'].hide_render=not death
 if death:action(bpy.data.objects['DEFX_Blood'],'COMPLETE_BLOOD_GROW' if args.animal=='fawn' else 'DEFX_BLOOD_GROW')
 return parts+([bpy.data.objects['DEFX_Blood']] if death else [])+([bpy.data.objects['DEFX_Arrow']] if c['clip']=='ArrowDeath' else [])
def cloud(obs):
 dg=bpy.context.evaluated_depsgraph_get();out=[]
 for o in obs:
  ev=o.evaluated_get(dg);v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);out.append(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])
 return np.concatenate(out)
lo=np.ones(3)*1e9;hi=-lo;minfloor=1e9;bone_scale_error=0;range_rows=[]
step=2 if prep['fps']==60 else 1
for c in clips:
 obs=setup(c);frames=list(range(c['first'],c['last']+1,step));frames+=[] if frames[-1]==c['last'] else [c['last']];c['frames']=frames
 for f in frames:
  sc.frame_set(f);bpy.context.view_layer.update();xyz=cloud(obs);assert np.isfinite(xyz).all();z=float(xyz[:,2].min());bodyz=float(cloud(parts)[:,2].min());assert not (args.animal=='fawn' and (c['clip']=='LyingIdle' or c['clip'] in ('Death','ArrowDeath') and f==c['last'])) or bodyz<=.025,('REST_CORPSE_FLOAT',c['clip'],f,bodyz);assert z>=-.0041,(c['clip'],f,z);minfloor=min(minfloor,z);lo=np.minimum(lo,xyz.min(axis=0));hi=np.maximum(hi,xyz.max(axis=0))
 range_rows.append({'clip':c['clip'],'first':c['first'],'last':c['last'],'sample_count':len(frames),'terminal_included':frames[-1]==c['last']})
target=Vector((lo+hi)/2);extent=0
for az in (45,135,225,315):
 cam.rotation_euler=(math.radians(60),0,math.radians(az));rot=np.array(cam.rotation_euler.to_matrix());corners=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]);uv=(corners-np.array(target))@rot;extent=max(extent,float(np.abs(uv[:,:2]).max()))
d.ortho_scale=extent*2/.85;rows=[]
for c in clips:
 obs=setup(c);frames=sorted(set(round(c['first']+(c['last']-c['first'])*u) for u in (0,.25,.5,.75,1))) if args.pilot else c['frames']
 for az in ((45,135,225,315) if args.pilot else (45,225)):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update()
  for k,f in enumerate(frames):
   sc.frame_set(f);bpy.context.view_layer.update();xyz=cloud(obs);view=(xyz-np.array(target))@np.array(cam.rotation_euler.to_matrix());assert np.abs(view[:,:2]).max()<d.ortho_scale*.495,(c['clip'],f,az,'crop')
   path=out/f'{c["clip"].lower()}_a{az}_{k:04d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'clip':c['clip'],'frame':f,'phase':k,'azimuth':az,'image':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
  print('RENDERED',args.animal,c['clip'],az,len(frames),flush=True)
(out/'manifest.json').write_text(json.dumps({'animal':args.animal,'scene':prep['scene'],'scene_sha256':prep['scene_sha256'],'rig':prep['rig'],'source_fps':prep['fps'],'review_fps':30,'source_frame_step':step,'pilot':args.pilot,'frame_coverage':range_rows,'minimum_floor_z':minfloor,'camera_elevation':30,'camera_target':list(target),'ortho_scale':d.ortho_scale,'resolution':288,'frames':rows,'provenance':gate,'status':'PROPOSED complete native-frame offline review; not exported/installed'},indent=2)+'\n',encoding='utf-8',newline='\n')
