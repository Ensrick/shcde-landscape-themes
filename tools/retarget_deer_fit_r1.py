"""Source-backed deer/stag trial: preserve skin, maps, rest rig and native clips.

Explicit rest-aware body transfer, original-length four-hoof IK, root contact.
No production atlas or game writes. Two donor profiles remain separate scenes.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
from mathutils import Matrix,Vector
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/deer_demo_fit_r1';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[Path(__file__),ROOT/'assets_src/deer_demo_r1/DEER_DEMO.fbx',ROOT/'assets_src/deer_demo_r1/T_Deer.png',ROOT/'assets_src/deer_demo_r1/T_Antler.png',ROOT/'assets_src/animals_quaternius/Deer.fbx',ROOT/'assets_src/animals_quaternius/Stag.fbx']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
def action(obj,a):
 obj.animation_data_create();obj.animation_data.use_nla=False;obj.animation_data.action=a
 if a and a.slots:obj.animation_data.action_slot=a.slots[0]
def sig(mesh):
 return hashlib.sha256(json.dumps({'v':[list(v.co) for v in mesh.data.vertices],'p':[list(p.vertices) for p in mesh.data.polygons],'uv':[list(v.uv) for l in mesh.data.uv_layers for v in l.data],'w':[[(g.group,g.weight) for g in v.groups] for v in mesh.data.vertices]},separators=(',',':')).encode()).hexdigest()
def linear(a):
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
reports=[]
for variant,donorfile in [('deer',inputs[4]),('stag',inputs[5])]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(inputs[1]),use_anim=True)
 t=next(o for o in bpy.data.objects if o.type=='ARMATURE');t.name='RealisticDeer_TARGET'
 mesh=next(o for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups);mesh.name='RealisticDeer_BODY'
 antlers=sorted([o for o in bpy.data.objects if o.type=='MESH' and not o.vertex_groups],key=lambda o:len(o.data.vertices),reverse=True)
 assert len(antlers)==2
 for i,o in enumerate(antlers):o.hide_render=variant=='deer' or i!=0;o.hide_set(o.hide_render)
 action(t,None)
 for a in bpy.data.actions:a.use_fake_user=True
 protected=sig(mesh);native_actions=[a.name for a in bpy.data.actions]
 coords=np.array([tuple(mesh.matrix_world@v.co) for v in mesh.data.vertices]);edges=np.array([tuple(e.vertices) for e in mesh.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(donorfile),use_anim=True)
 source_objects=[o for o in bpy.data.objects if o not in before];s=next(o for o in source_objects if o.type=='ARMATURE');s.name='QuaterniusDeer_SOURCE'
 clips={a.name.split('|')[-1]:a for a in bpy.data.actions if a.name.startswith('AnimalArmature|') and a.name.count('|')==1}
 mapping={'Pelvis':'Back','Spine1':'Torso','Spine2':'Torso2','Chest':'Torso3','Neck1':'Neck1','Neck2':'Neck2','Neck3':'Neck3','Head':'Head','Tail1':'Tail1','Tail2':'Tail2','Tail3':'Tail3','Tail4':'Tail3'}
 for side in ('L','R'):
  for k in range(1,4):
   if f'Ear{k}.{side}' in s.pose.bones:mapping[f'Ear{side}{k}']=f'Ear{k}.{side}'
  mapping.update({f'LegF{side}Collarbone':f'FrontShoulder.{side}',f'LegF{side}1':f'FrontUpperLeg.{side}',f'LegF{side}2':f'FrontLowerLeg.{side}',f'LegF{side}3':f'FrontLowerLeg.{side}',f'LegF{side}Ankle':f'FF.{side}',f'LegB{side}1':f'BackLeg.{side}',f'LegB{side}2':f'BackUpperLeg.{side}',f'LegB{side}3':f'BackLowerLeg.{side}',f'LegB{side}Ankle':f'FFB.{side}'})
 assert all(k in t.pose.bones and v in s.pose.bones for k,v in mapping.items())
 T={b.name:b.matrix_local.copy() for b in t.data.bones};S={b.name:b.matrix_local.copy() for b in s.data.bones}
 ratio=(t.matrix_world@T['Pelvis'].translation).z/(s.matrix_world@S['Back'].translation).z
 assert .2<ratio<.6 and T['Head'].translation.y<T['Pelvis'].translation.y
 sc=bpy.context.scene;sc.render.fps=30
 root=bpy.data.objects.new('CONTACT_ROOT',None);sc.collection.objects.link(root);t.parent=root
 limbs=[]
 for side in ('L','R'):
  for fore in (True,False):
   bone=f'Leg{"F" if fore else "B"}{side}3';ankle=f'Leg{"F" if fore else "B"}{side}Ankle';source=f'IK{"Front" if fore else "Back"}Leg.{side}'
   empty=bpy.data.objects.new('HOOF_TARGET_'+bone,None);sc.collection.objects.link(empty)
   con=t.pose.bones[bone].constraints.new('IK');con.target=empty;con.chain_count=3;con.use_tail=True;con.use_stretch=False;con.iterations=128;con.influence=0
   limbs.append((bone,source,empty,t.matrix_world@t.data.bones[ankle].head_local,s.matrix_world@s.data.bones[source].head_local,con))
 rows=[]
 for clip in ['Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating','Death','Attack_Headbutt','Attack_Kick']:
  src=clips[clip];action(s,src);raw=bpy.data.actions.new('RAW_ROTATION_'+clip);raw.use_fake_user=True;action(t,raw)
  for p in t.pose.bones:p.rotation_mode='QUATERNION'
  for f in range(int(src.frame_range[0]),math.ceil(src.frame_range[1])+1):
   sc.frame_set(f);bpy.context.view_layer.update();desired={}
   for p in t.pose.bones:
    rest=T[p.name]
    if p.parent:
     loc=(desired[p.parent.name]@T[p.parent.name].inverted()@rest).translation
     rot=desired[p.parent.name].to_quaternion()@T[p.parent.name].to_quaternion().inverted()@rest.to_quaternion()
    else:loc=rest.translation.copy();rot=rest.to_quaternion()
    if p.name in mapping:
     key=mapping[p.name];delta=s.pose.bones[key].matrix.to_quaternion()@S[key].to_quaternion().inverted();rot=delta@rest.to_quaternion()
     if p.name=='Pelvis':loc+=t.matrix_world.inverted().to_3x3()@(s.matrix_world.to_3x3()@((s.pose.bones[key].matrix.translation-S[key].translation)*ratio))
    desired[p.name]=Matrix.LocRotScale(loc,rot,Vector((1,1,1)))
    p.matrix_basis=p.bone.convert_local_to_pose(desired[p.name],rest,parent_matrix=desired[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=T[p.parent.name] if p.parent else Matrix.Identity(4),invert=True)
    for channel in ('location','rotation_quaternion','scale'):p.keyframe_insert(channel,frame=f,group=p.name)
  baked=[];ikchecks=[]
  for *_,con in limbs:con.influence=1
  for f in range(int(src.frame_range[0]),math.ceil(src.frame_range[1])+1):
   sc.frame_set(f);bpy.context.view_layer.update()
   for bone,key,empty,rt,rs,con in limbs:empty.location=rt+(s.matrix_world@s.pose.bones[key].head-rs)*ratio
   bpy.context.view_layer.update()
   baked.append((f,{p.name:p.matrix.copy() for p in t.pose.bones}))
   ikchecks.append(max((t.matrix_world@t.pose.bones[bone].tail-empty.location).length for bone,key,empty,rt,rs,con in limbs))
  for *_,con in limbs:con.influence=0
  final=bpy.data.actions.new('QT_TRANSFER_'+clip);final.use_fake_user=True;action(t,final)
  for f,matrices in baked:
   for p in t.pose.bones:
    p.matrix_basis=p.bone.convert_local_to_pose(matrices[p.name],T[p.name],parent_matrix=matrices[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=T[p.parent.name] if p.parent else Matrix.Identity(4),invert=True)
    for channel in ('location','rotation_quaternion','scale'):p.keyframe_insert(channel,frame=f,group=p.name)
  linear(final)
  ground=bpy.data.actions.new('GROUND_'+clip);ground.use_fake_user=True;action(root,ground)
  checks=[]
  for j in range(int((src.frame_range[1]-src.frame_range[0])*4)+1):
   f=float(src.frame_range[0])+j*.25;sc.frame_set(int(f),subframe=f-int(f));root.location=(0,0,0);bpy.context.view_layer.update()
   ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert xyz.shape==(6616,3) and np.isfinite(xyz).all()
   lift=max(0,.001-float(xyz[:,2].min()));assert lift<.27,(variant,clip,f,'contact lift excessive',lift)
   root.location.z=lift;root.keyframe_insert('location',frame=f)
   stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
   scaleerr=max(max(abs(c-1) for c in p.scale) for p in t.pose.bones)
   assert scaleerr<.001 and np.percentile(stretch,95)<1.5,(variant,clip,f,'skin widespread deformation')
   checks.append({'frame':f,'lift':lift,'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch.max()),'bone_scale_error':scaleerr})
  linear(ground)
  rows.append({'clip':clip,'source_action':src.name,'range':list(src.frame_range),'max_hoof_target_error_m':max(ikchecks),'checks':checks})
  print('DEER_FIT',variant,clip,len(checks),max(ikchecks),max(c['edge_stretch_max'] for c in checks),flush=True)
 for bone,key,empty,rt,rs,con in limbs:t.pose.bones[bone].constraints.remove(con);bpy.data.objects.remove(empty,do_unlink=True)
 for o in source_objects:o.hide_render=True;o.hide_set(True)
 action(s,None);action(t,bpy.data.actions['QT_TRANSFER_Idle']);action(root,bpy.data.actions['GROUND_Idle']);sc.frame_set(1)
 assert sig(mesh)==protected,'Protected skin changed'
 sc.frame_start=1;sc.frame_end=101
 path=OUT/(variant+'_fit_r1.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
 reports.append({'variant':variant,'status':'PROPOSED; complete material review and author approval required','provenance':gate,'mapping':mapping,'source_motion_scale':ratio,'preserved_mesh_signature':protected,'original_demo_actions':native_actions,'antlers':'largest original mesh only' if variant=='stag' else 'hidden original antler meshes','actions':rows,'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(OUT/'fit_report_r1.json').write_bytes((json.dumps({'status':'PROPOSED - not exported or installed','variants':reports},indent=2)+'\n').encode())
