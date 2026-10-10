"""Full saved bear locomotion review with one fixed camera/scale and anchor."""
from pathlib import Path
import sys,json,hashlib,math
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
base=ROOT/'work/bear_inplace_r1/candidate_v2';prep=json.loads((base/'prepare.json').read_bytes());src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256']
audit=json.loads((base/'saved_audit.json').read_bytes());assert audit['scene_sha256']==sha(src)
out=base/'render_full_v3';assert not out.exists();out.mkdir()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=bpy.data.objects['RigRoot'];root=bpy.data.objects['CONTACT_ROOT'];mesh=bpy.data.objects['sm_3_0_0']
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a.slots:o.animation_data.action_slot=a.slots[0]
def setup(c):assign(rig,bpy.data.actions[c['action']]);assign(root,bpy.data.actions[c['ground']])
def points():
 ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
for o in bpy.data.objects:
 if o.type=='LIGHT' or o.name in ('DEFX_Arrow','DEFX_Blood','Chest_Arrow','Corpse_Pool'):o.hide_render=True
sc.render.engine='BLENDER_EEVEE';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
if hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=16
world=bpy.data.worlds.new('BearInplaceFill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=world
for name,kind,energy,pos in [('InplaceSun','SUN',2.5,None),('InplaceArea','AREA',600,(0,-3,6))]:
 d=bpy.data.lights.new(name,kind);d.energy=energy;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
 if kind=='SUN':d.angle=math.radians(10);o.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
 else:d.shape='DISK';d.size=8;o.location=pos;o.rotation_euler=(Vector((0,0,.4))-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('InplaceCamera');cam=bpy.data.objects.new('InplaceCamera',d);sc.collection.objects.link(cam);sc.camera=cam;d.type='ORTHO'
clouds=[]
for c in prep['clips']:
 setup(c)
 for f in range(c['range'][0],c['range'][1]+1):sc.frame_set(f);bpy.context.view_layer.update();clouds.append(points())
xyz=np.concatenate(clouds);lo=xyz.min(axis=0);hi=xyz.max(axis=0);target=Vector((lo+hi)/2);extent=0
for az in (45,225):
 cam.rotation_euler=(math.radians(60),0,math.radians(az));view=(xyz-np.array(target))@np.array(cam.rotation_euler.to_matrix());extent=max(extent,float(np.abs(view[:,:2]).max()))
d.ortho_scale=2*extent/.85;rows=[];anchors={}
for c in prep['clips']:
 setup(c)
 for az in (45,225):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update();rot=np.array(cam.rotation_euler.to_matrix());p=(-np.array(target))@rot;anchors[str(az)]=[float(256+p[0]/d.ortho_scale*512),float(256-p[1]/d.ortho_scale*512)];json.dumps(anchors)
  for f in range(c['range'][0],c['range'][1]+1):
   sc.frame_set(f);bpy.context.view_layer.update();view=(points()-np.array(target))@rot;assert np.abs(view[:,:2]).max()<d.ortho_scale*.495
   path=out/f'{c["clip"].lower()}_a{az}_f{f:04d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'clip':c['clip'],'frame':f,'azimuth':az,'image':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
  print('BEAR_INPLACE_RENDERED',c['clip'],az,flush=True)
(out/'manifest.json').write_bytes((json.dumps({'source':prep['scene'],'source_sha256':sha(src),'provenance':gate,'fps':30,'resolution':512,'camera_elevation':30,'camera_target':list(target),'ortho_scale':d.ortho_scale,'projected_world_zero_pixels':anchors,'frames':rows,'fixed_camera_entire_clip':True,'status':'PROPOSED offline review; no sprite export'},indent=2)+'\n').encode())
