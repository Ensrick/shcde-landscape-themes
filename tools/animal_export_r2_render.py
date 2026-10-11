"""Headless eight-facing exporter from accepted scenes; no motion or geometry edits."""
from pathlib import Path
import json,hashlib,sys,math,argparse
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--pilot',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.plan=a.plan.resolve();a.out=a.out.resolve()
plan=json.loads(a.plan.read_bytes()); jobs=[j for j in plan['jobs'] if j['species']==a.species]; assert jobs
a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Verify all approved scene bytes and their exact registered source lineage.
registry=json.loads((ROOT/'docs/assets/landscape_assets.json').read_bytes())
for j in jobs:assert sha(ROOT/j['scene'])==j['sha256'],j['scene']
inputs={}
for path in plan['provenance_inputs']:
 inputs[path]=sha(ROOT/path)
gate=check({'input_sha256':inputs},registry)
rows=[];loaded=None;calibration=None
def assign(obj,name):
 obj.animation_data_create();obj.animation_data.use_nla=False;obj.animation_data.action=bpy.data.actions[name]
 if obj.animation_data.action.slots:obj.animation_data.action_slot=obj.animation_data.action.slots[0]
def points(obs):
 dg=bpy.context.evaluated_depsgraph_get();clouds=[]
 for o in obs:
  ev=o.evaluated_get(dg);v=np.empty(len(ev.data.vertices)*3);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);clouds.append(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])
 return np.concatenate(clouds)
for j in jobs:
 if loaded!=j['scene']:
  bpy.ops.wm.open_mainfile(filepath=str(ROOT/j['scene']),load_ui=False,use_scripts=False);loaded=j['scene'];sc=bpy.context.scene
  for img in bpy.data.images:
   if img.source=='FILE' and not img.packed_file and not Path(bpy.path.abspath(img.filepath)).is_file():
    matches=list((ROOT/'assets_src').rglob(Path(img.filepath.replace('\\','/')).name))
    assert len(matches)==1,(img.name,img.filepath,len(matches))
    img.filepath=str(matches[0]);img.reload()
  for o in bpy.data.objects:
   if o.type in ['LIGHT','CAMERA'] or o.name in ['Chest_Arrow','Corpse_Pool'] or 'Floor' in o.name or 'Ground' in o.name or o.name.startswith('REVIEW_'):o.hide_render=True
  sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.cycles.use_light_tree=False;sc.cycles.max_bounces=2
  prefs=bpy.context.preferences.addons['cycles'].preferences
  for typ in ['OPTIX','CUDA']:
   try:
    prefs.compute_device_type=typ;prefs.get_devices()
    if any(d.type==typ for d in prefs.devices):
     for d in prefs.devices:d.use=d.type==typ
     sc.cycles.device='GPU';break
   except Exception:pass
  sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
  sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
  w=bpy.data.worlds.new('AnimalSpriteFill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
  d=bpy.data.lights.new('AnimalSpriteSun','SUN');d.energy=2.5;d.angle=math.radians(10);sun=bpy.data.objects.new(d.name,d);sc.collection.objects.link(sun);sun.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
  bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.006));floor=bpy.context.object;floor.is_shadow_catcher=True;floor.hide_render=True;floor.name='AnimalSpriteShadow'
  cd=bpy.data.cameras.new('AnimalSpriteCamera');cam=bpy.data.objects.new(cd.name,cd);sc.collection.objects.link(cam);sc.camera=cam;cd.type='ORTHO'
 rig=bpy.data.objects[j['rig']];root=bpy.data.objects['CONTACT_ROOT'];assign(rig,j['action']);assign(root,j['ground'])
 for name in ['DEFX_Arrow','DEFX_Blood']:
  if name in bpy.data.objects:bpy.data.objects[name].hide_render=not (j['clip']=='ArrowDeath' if name=='DEFX_Arrow' else j['clip'] in ['Death','ArrowDeath'])
 if j['clip'] in ['Death','ArrowDeath'] and 'DEFX_Blood' in bpy.data.objects:assign(bpy.data.objects['DEFX_Blood'],'COMPLETE_BLOOD_GROW' if a.species=='fawn' else 'DEFX_BLOOD_GROW')
 parts=[bpy.data.objects[n] for n in j['parts']] if j['parts'] else [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and (o.name=='RealisticDeer_BODY' or o.name.startswith('Deer_Antler'))]
 for o in parts:o.hide_render=False
 if calibration is None:
  sc.frame_set(round(j['first']));bpy.context.view_layer.update();cloud=points(parts);lo=cloud.min(0);hi=cloud.max(0);ct=(lo+hi)/2;ct[0]=0;ct[1]=0
  # Fixed world scale for ALL states of a species. No pose-by-pose resizing.
  rot=Vector((math.radians(60),0,math.radians(45))).to_tuple();cam.rotation_euler=rot
  view=cloud@np.array(cam.rotation_euler.to_matrix());height=view[:,1].max()-view[:,1].min();target=plan['native_heights'][a.species]
  ortho=height/(target/128);calibration={'target':ct.tolist(),'ortho':float(ortho),'reference_action':j['clip'],'native_height':target}
 cd.ortho_scale=calibration['ortho']*2;target=Vector(calibration['target'])
 phases=[0] if a.pilot else list(range(j['phases']))
 angles=[0,1,2,3,4,5,6,7] if a.pilot else range(8)
 for facing in angles:
  az=225-facing*45;cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20));rot=np.array(cam.rotation_euler.to_matrix());zero=(-np.array(target))@rot;anchor=[float(256+zero[0]/cd.ortho_scale*512),float(256-zero[1]/cd.ortho_scale*512)]
  for k in phases:
   f=j['first']+(j['last']-j['first'])*(k/(j['phases']-1) if not j.get('loop',False) else k/j['phases']) if j['phases']>1 else (j['last'] if j['clip'] in ['Death','ArrowDeath'] else j['first']);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   path=a.out/f'{j["species"]}_{j["clip"]}_{j["phases"]}_d{facing}_p{k:03}.png'
   if not path.exists():sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
   rows.append({'species':a.species,'clip':j['clip'],'phase':k,'phases':j['phases'],'facing':facing,'source_frame':f,'image':path.name,'sha256':sha(path),'anchor':anchor})
  print('ANIMAL_EXPORT',a.species,j['clip'],facing,len(phases),flush=True)
 if a.pilot:break
(a.out/'render.json').write_text(json.dumps({'rows':rows,'calibration':calibration,'provenance':gate,'source_plan_sha256':sha(a.plan),'pilot':a.pilot},indent=2)+'\n',encoding='utf-8')
