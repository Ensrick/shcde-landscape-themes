"""Reopened complete sit contact/deformation audit and fixed full-envelope review."""
from pathlib import Path
import bpy,sys,json,hashlib,math,ast,argparse
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--scene',default='work/wolf_sit_r6');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=ROOT/args.scene;rec=json.loads((base/'prepare.json').read_text(encoding='utf-8'));src=ROOT/rec['scene'];assert sha(src)==rec['scene_sha256'];assert sha(ROOT/rec['source_scene'])==rec['source_sha256']
helper=ROOT/'tools/animal_death_effects_r1_prepare.py';gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in (Path(__file__),helper)}})
tree=ast.parse(helper.read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),str(helper),'exec'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;t=bpy.data.objects['RealisticWolf_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticWolf_MESH']
assert geometry(rec['original_objects'])==rec['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in rec['original_actions'].items())
def points():
 ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world);return v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
mat=np.array(body.matrix_world);rest=np.array([list(v.co) for v in body.data.vertices])@mat[:3,:3].T+mat[:3,3];edges=np.array([tuple(e.vertices) for e in body.data.edges]);lengths=np.linalg.norm(rest[edges[:,1]]-rest[edges[:,0]],axis=1);good=lengths>.005;edges=edges[good];lengths=lengths[good]
pawids={}
for name in ('LegFLAnkle','LegFRAnkle','LegBLAnkle','LegBRAnkle'):
 group=body.vertex_groups[name].index;pawids[name]=[v.index for v in body.data.vertices if any(g.group==group and g.weight>=.5 for g in v.groups)];assert len(pawids[name])>=8,(name,'empty paw skin selection')
audit=[];clouds=[];ends={}
for recclip in rec['actions']:
 clip=recclip['clip'];action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);first,last=map(round,t.animation_data.action.frame_range)
 for j in range((last-first)*4+1):
  f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();xyz=points();stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
  paws={n:list(t.matrix_world@t.pose.bones[n].tail) for n in ('LegFL3','LegFR3','LegBL3','LegBR3')}
  audit.append({'clip':clip,'frame':f,'min_z':float(xyz[:,2].min()),'p95_edge_stretch':float(np.percentile(stretch,95)),'max_edge_stretch':float(stretch.max()),'bone_scale_error':max(abs(v-1) for b in t.pose.bones for v in b.scale),'paw_skin_min_z':{n:float(xyz[ids,2].min()) for n,ids in pawids.items()},'paw_skin_p10_z':{n:float(np.percentile(xyz[ids,2],10)) for n,ids in pawids.items()},'paws':paws,'pelvis':list(t.matrix_world@t.pose.bones['Pelvis'].head)})
  if j%4==0:clouds.append(xyz)
  if j==0:ends[(clip,'start')]=xyz
  if j==(last-first)*4:ends[(clip,'end')]=xyz
ok=all(a['min_z']>=-.0041 and a['p95_edge_stretch']<1.5 and a['bone_scale_error']<.001 for a in audit)
support=all(max(a['paw_skin_min_z']['LegFLAnkle'],a['paw_skin_min_z']['LegFRAnkle'])<.035 for a in audit if a['clip']=='SittingIdle');ok=ok and support
joins={f'{a}->{b}':float(np.max(np.linalg.norm(ends[(a,'end')]-ends[(b,'start')],axis=1))) for a,b in [('SitDown','SittingIdle'),('SittingIdle','SitRise')]}
(base/'audit.json').write_text(json.dumps({'scene_sha256':sha(src),'status':'PASS_SAMPLED' if ok else 'FAILED_SAMPLED','samples':len(audit),'seated_front_paw_support_pass':support,'joins_vertex_max_m':joins,'rows':audit,'limits':{'floor_m':-.0041,'edge_p95':1.5,'bone_scale_error':.001},'limitations':'No canine anatomical certification or complete self-collision test; multi-angle full-motion review required'},indent=2)+'\n',encoding='utf-8')
if not args.pilot:
 assert not rec['status'].startswith('DIAGNOSTIC'),('incomplete pose probe cannot render a complete review')
 assert ok,('saved full-motion skin audit failed; inspect preserved audit and pilot')
for o in bpy.data.objects:
 if o.type=='LIGHT':o.hide_render=True
sc.render.engine='BLENDER_EEVEE';sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=sc.render.resolution_y=384;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
if hasattr(sc,'eevee') and hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=16
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
w=bpy.data.worlds.new('SIT_ReviewFill');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.78,.86,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.75;sc.world=w
sun=bpy.data.lights.new('SIT_ReviewSun','SUN');sun.energy=2.5;sun.angle=math.radians(10);light=bpy.data.objects.new('SIT_ReviewSun',sun);sc.collection.objects.link(light);light.rotation_euler=tuple(map(math.radians,(35,-20,-35)))
fill=bpy.data.lights.new('SIT_ReviewArea','AREA');fill.energy=600;fill.shape='DISK';fill.size=8;fo=bpy.data.objects.new('SIT_ReviewArea',fill);sc.collection.objects.link(fo);fo.location=(0,-3,6);fo.rotation_euler=(Vector((0,0,.4))-fo.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.006));floor=bpy.context.object;floor.name='SIT_ReviewGround';mat=bpy.data.materials.new('SIT_ReviewGround');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.115,.08,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;floor.data.materials.append(mat)
data=bpy.data.cameras.new('SIT_Camera');cam=bpy.data.objects.new('SIT_Camera',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO';cloud=np.concatenate(clouds);lo=cloud.min(axis=0);hi=cloud.max(axis=0);target=Vector((lo+hi)/2);data.ortho_scale=float(np.max(hi-lo)*2.5);extent=0
def projection(xyz):
 zero=np.array(world_to_camera_view(sc,cam,Vector((0,0,0))))[:2];basis=np.array([np.array(world_to_camera_view(sc,cam,Vector(v)))[:2]-zero for v in ((1,0,0),(0,1,0),(0,0,1))]);return xyz@basis+zero
for az in (45,135,225,315):
 cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20));bpy.context.view_layer.update();extent=max(extent,float(np.abs(projection(cloud)-.5).max()))
data.ortho_scale*=extent/.45
bank=base/('pilot' if args.pilot else 'full');assert not bank.exists();bank.mkdir();images=[]
for recclip in rec['actions']:
 clip=recclip['clip'];action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);first,last=map(round,t.animation_data.action.frame_range)
 frames=[first+(last-first)*u for u in (0,.25,.5,.75,1)] if args.pilot else list(range(first,last+1))
 for az in ((45,135,225,315) if args.pilot else (45,225)):
  cam.rotation_euler=(math.radians(60),0,math.radians(az));cam.location=target+cam.rotation_euler.to_quaternion()@Vector((0,0,20))
  for k,f in enumerate(frames):
   sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();uv=projection(points());assert np.all(uv>.005) and np.all(uv<.995),(clip,az,f,'crop');path=bank/f'{clip.lower()}_a{az}_{k:03d}.png';sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);images.append({'clip':clip,'azimuth':az,'frame':f,'phase':k,'image':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
  print('WOLF_SIT_REVIEW',clip,az,len(frames),flush=True)
(bank/'manifest.json').write_text(json.dumps({'status':('DIAGNOSTIC pose probe only' if rec['status'].startswith('DIAGNOSTIC') else ('PROPOSED' if ok else 'FAILED diagnostic pilot')),'scene_sha256':sha(src),'resolution':384,'camera_elevation':30,'target':list(target),'ortho_scale':data.ortho_scale,'fps':30,'audit_pass':ok,'provenance':gate,'frames':images},indent=2)+'\n',encoding='utf-8')
