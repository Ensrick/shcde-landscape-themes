"""Wolf rest adaptation from complete human-authored WildMesh bear clips.

Preserve R8, including every existing non-rest action and original source skin.
Body/feet use the whole donor; head raise distributes across the neck chain.
No model/weight edits, no source publication, no atlas or installation.
"""
from pathlib import Path
import bpy,json,sys,hashlib,math
import numpy as np
from mathutils import Vector,Matrix,Quaternion
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/wolf_rest_r12';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
files=[Path(__file__),ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx']
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
source=ROOT/'work/wolf_native_r8/wolf_native_r8.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()=='491f8e137b0405fce748932e5f459b675927ee035a9916643a0603e6bec453ad'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);t=bpy.data.objects['RealisticWolf_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH'];root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene

def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def pose_basis(m):
 for p in t.pose.bones:p.matrix_basis=p.bone.convert_local_to_pose(m[p.name],p.bone.matrix_local,parent_matrix=m[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
def basis_snapshot():return {p.name:p.matrix_basis.copy() for p in t.pose.bones}
def apply_basis(m):
 for p in t.pose.bones:p.matrix_basis=m[p.name]
def rigid_native_projection():
 # IK matrices may contain tiny scale/shear. Reconstruct the complete pose
 # with original native parent offsets and unit-scale world rotations.
 bpy.context.view_layer.update();current={p.name:p.matrix.copy() for p in t.pose.bones};rigid={}
 for p in t.pose.bones:
  rest=T[p.name]
  loc=(rigid[p.parent.name]@T[p.parent.name].inverted()@rest).translation if p.parent else rest.translation.copy()
  if p.name=='Pelvis':loc=current[p.name].translation.copy()
  rigid[p.name]=Matrix.LocRotScale(loc,current[p.name].to_quaternion().normalized(),Vector((1,1,1)))
 pose_basis(rigid)
def mix(a,b,u):
 out={}
 for n in a:
  la,qa,sa=a[n].decompose();lb,qb,sb=b[n].decompose();out[n]=Matrix.LocRotScale(la.lerp(lb,u),qa.slerp(qb,u),sa.lerp(sb,u))
 return out

action(t,bpy.data.actions['QT_TRANSFER_Idle']);action(root,bpy.data.actions['GROUND_Idle']);sc.frame_set(1);bpy.context.view_layer.update();standing=basis_snapshot();standroot=root.location.copy();head_up=t.pose.bones['Head'].matrix.to_quaternion().copy();neck_up={n:Quaternion((1,0,0),math.radians({'Neck1':-50,'Neck2':-40,'Neck3':-20}[n]))@t.pose.bones[n].matrix.to_quaternion().copy() for n in ('Neck1','Neck2','Neck3')}
T={b.name:b.matrix_local.copy() for b in t.data.bones};tw=t.matrix_world.copy();tq=tw.to_quaternion()
before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx'),use_anim=True)
s=next(o for o in bpy.data.objects if o not in before and o.type=='ARMATURE');s.name='BearRest_SOURCE';s.data.pose_position='POSE';source_objects=[o for o in bpy.data.objects if o not in before]
for o in source_objects:o.hide_render=True;o.hide_set(True)
source_actions={a.name.split('|')[1]:a for a in bpy.data.actions if a.name.startswith('RigRoot|')}
S={b.name:b.matrix_local.copy() for b in s.data.bones};sw=s.matrix_world.copy();sq=sw.to_quaternion();ratio=(tw@T['Pelvis'].translation).z/(sw@S['RigPelvis'].translation).z;assert .2<ratio<2
mapping={'Pelvis':'RigPelvis','Spine1':'RigSpine1','Spine2':'RigSpine2','Chest':'RigChest','Neck1':'RigNeck1','Neck2':'RigNeck2','Neck3':'RigNeck2','Head':'RigHead','Tail1':'RigTail1','Tail2':'RigTail2','Tail3':'RigTail2'}
for side in ('L','R'):
 for part in ('F','B'):
  for i in (1,2,3):mapping[f'Leg{part}{side}{i}']=f'Rig{side}{part}Leg{min(i,2)}'
  mapping[f'Leg{part}{side}Ankle']=f'Rig{side}{part}LegAnkle'
  if part=='F':mapping[f'Leg{part}{side}Collarbone']=f'Rig{side}{part}LegCollarbone'
assert all(n in t.pose.bones and sn in s.pose.bones for n,sn in mapping.items())
limbs=[]
for part in ('F','B'):
 for side in ('L','R'):
  n=f'Leg{part}{side}3';sn=f'Rig{side}{part}LegAnkle';e=bpy.data.objects.new('PAW_TARGET_'+n,None);sc.collection.objects.link(e);c=t.pose.bones[n].constraints.new('IK');c.target=e;c.chain_count=3;c.use_tail=True;c.use_stretch=False;c.iterations=128;c.influence=0
  limbs.append((n,sn,e,c))
tail_target=bpy.data.objects.new('REST_TAIL_TARGET',None);sc.collection.objects.link(tail_target);tail_ik=t.pose.bones['Tail4'].constraints.new('IK');tail_ik.target=tail_target;tail_ik.chain_count=4;tail_ik.use_stretch=False;tail_ik.use_tail=True;tail_ik.iterations=128;tail_ik.influence=0
coords=np.array([tuple(tw@v.co) for v in mesh.data.vertices]);edges=np.array([tuple(e.vertices) for e in mesh.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
bodygroups={mesh.vertex_groups[n].index for n in ('Pelvis','Spine1','Spine2','Chest')};bodyids=np.array([v.index for v in mesh.data.vertices if sum(g.weight for g in v.groups if g.group in bodygroups)>.8]);assert len(bodyids)>100
reports=[];clips={}
for name,src in [('LieDown','Trans_Stand_to_Lying'),('LyingIdle','Lying_Breathing_01'),('Rise','Trans_Lying_to_Stand')]:
 a=source_actions[src];action(s,a);action(t,None);action(root,None);root.location=(0,0,0);rows=[];start,end=a.frame_range
 for f in range(math.floor(start),math.ceil(end)+1):
  sc.frame_set(f);bpy.context.view_layer.update();desired={}
  delta_head=tq.inverted()@sq@(s.pose.bones['RigHead'].matrix.to_quaternion()@S['RigHead'].to_quaternion().inverted())@sq.inverted()@tq
  original_head=delta_head@T['Head'].to_quaternion();raise_delta=head_up@original_head.inverted()
  # The complete source already has side-rest; gently unroll/raise neck/head as torso lowers.
  roll=abs((s.pose.bones['RigPelvis'].matrix.to_quaternion()@S['RigPelvis'].to_quaternion().inverted()).to_euler().y);u=min(1,roll/math.radians(60));u=u*u*(3-2*u)
  for p in t.pose.bones:
   rest=T[p.name];loc=(desired[p.parent.name]@T[p.parent.name].inverted()@rest).translation if p.parent else rest.translation.copy();inherited=desired[p.parent.name].to_quaternion()@T[p.parent.name].to_quaternion().inverted()@rest.to_quaternion() if p.parent else rest.to_quaternion()
   if p.name in mapping:
    sn=mapping[p.name];delta=tq.inverted()@sq@(s.pose.bones[sn].matrix.to_quaternion()@S[sn].to_quaternion().inverted())@sq.inverted()@tq;rot=delta@rest.to_quaternion()
    if p.name=='Pelvis':loc+=tw.inverted().to_3x3()@((sw@s.pose.bones[sn].matrix.translation-sw@S[sn].translation)*ratio)
   else:rot=inherited
   if p.name in ('Neck1','Neck2','Neck3','Head'):
    w={'Neck1':.2,'Neck2':.5,'Neck3':.8,'Head':1}[p.name];rot=Quaternion().slerp(raise_delta,u*w)@rot
    if p.name in neck_up:rot=rot.slerp(neck_up[p.name],u*{'Neck1':.75,'Neck2':.9,'Neck3':1}[p.name])
   desired[p.name]=Matrix.LocRotScale(loc,rot,Vector((1,1,1)))
  pose_basis(desired)
  for n,sn,e,c in limbs:
   e.location=tw@T[n].translation+(tw@(T[n].to_3x3()@Vector((0,t.data.bones[n].length,0))))-tw@Vector((0,0,0))+(sw@s.pose.bones[sn].head-sw@S[sn].translation)*ratio+Vector((0,0,.09*u));c.influence=1
  bpy.context.view_layer.update();tail_head=tw@t.pose.bones['Tail1'].head;back=tw@t.pose.bones['Pelvis'].head-tw@t.pose.bones['Chest'].head;back.z=0;back.normalize();tail_target.location=tail_head+back*sum(t.data.bones['Tail'+str(i)].length*tw.to_scale().x for i in (1,2,3,4))*.82;tail_target.location.z=.065;tail_ik.influence=u;bpy.context.view_layer.update();m={p.name:p.matrix.copy() for p in t.pose.bones};errors={n:(tw@t.pose.bones[n].tail-e.location).length for n,sn,e,c in limbs}
  for _,_,_,c in limbs:c.influence=0
  tail_ik.influence=0
  pose_basis(m);bpy.context.view_layer.update();rows.append((basis_snapshot(),{'source_frame':f,'source_action':a.name,'paw_target_errors_m':errors,'head_raise_amount':u}))
 clips[name]=rows
for n,sn,e,c in limbs:t.pose.bones[n].constraints.remove(c);bpy.data.objects.remove(e,do_unlink=True)
t.pose.bones['Tail4'].constraints.remove(tail_ik);bpy.data.objects.remove(tail_target,do_unlink=True)
# Source transitions join the complete source resting pose, then standing, without a snap.
def join(a,b,count):return [(mix(a,b,(i/count)**2*(3-2*i/count)),{'source':'whole-pose join'}) for i in range(1,count+1)]
clips['LieDown']=[(standing,{'source':'protected standing'})]+join(standing,clips['LieDown'][0][0],15)+clips['LieDown']+join(clips['LieDown'][-1][0],clips['LyingIdle'][0][0],15)
clips['Rise']=join(clips['LyingIdle'][0][0],clips['Rise'][0][0],15)+clips['Rise']+join(clips['Rise'][-1][0],standing,15)
for name,rows in clips.items():
 for prefix in ('NATIVE_','GROUND_'):
  old=bpy.data.actions[prefix+name];old.name='REJECTED_R8_'+prefix+name;old.use_fake_user=True
 a=bpy.data.actions.new('NATIVE_'+name);a.use_fake_user=True;g=bpy.data.actions.new('GROUND_'+name);g.use_fake_user=True;action(t,a);action(root,g);checks=[]
 for i,(base,info) in enumerate(rows,1):
  apply_basis(base);rigid_native_projection();root.location=(0,0,0);bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);lift=.001-float(xyz[:,2].min());root.location.z=lift;bpy.context.view_layer.update()
  for p in t.pose.bones:
   for ch in ('location','rotation_quaternion','scale'):p.keyframe_insert(ch,frame=i,group=p.name)
  root.keyframe_insert('location',frame=i)
  ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths;checks.append({'frame':i,'body_min_z':float(xyz[bodyids,2].min()),'min_z':float(xyz[:,2].min()),'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch.max()),**info})
 for out in (a,g):
  for l in out.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
 reports.append({'clip':name,'source_clip':src if False else {'LieDown':'Trans_Stand_to_Lying','LyingIdle':'Lying_Breathing_01','Rise':'Trans_Lying_to_Stand'}[name],'frames':len(rows),'checks':checks,'geometry_status':'PASS_SAMPLED' if max(c['edge_stretch_p95'] for c in checks)<1.5 else 'FAILED'})
 print('SIDE_REST',name,len(rows),'body rest',checks[-1]['body_min_z'],'skin',max(c['edge_stretch_p95'] for c in checks),flush=True)
for o in source_objects:o.hide_render=True;o.hide_set(True)
for prop in ('Chest_Arrow','Corpse_Pool'):bpy.data.objects[prop].hide_render=True;action(bpy.data.objects[prop],None)
action(t,bpy.data.actions['NATIVE_LyingIdle']);action(root,bpy.data.actions['GROUND_LyingIdle']);sc.frame_set(1);sc.frame_start=1;sc.frame_end=len(clips['LyingIdle']);sc.render.fps=30
path=OUT/'wolf_rest_r12.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path));(OUT/'rest_report_r12.json').write_bytes((json.dumps({'status':'PROPOSED; anatomy, paw orientation, support and full motion review pending','provenance':gate,'source_scene_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'mapping':mapping,'root_translation_ratio':ratio,'actions':reports},indent=2)+'\n').encode())
