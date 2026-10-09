"""Separate full-action corpse contact finish: wolf tail; stag antler neck chain.

Sources protected. Anatomical targets and complete evaluated pose checks, no
mesh distortion, no atlas, no installation. An infeasible target stays FAILED.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
from mathutils import Matrix,Vector,Quaternion
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['wolf','stag'],required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);wolf=args.animal=='wolf'
source=ROOT/('work/wolf_native_r7/wolf_native_r7.blend' if wolf else 'work/deer_demo_fit_r1/stag_fit_r1.blend');OUT=ROOT/('work/wolf_native_r8' if wolf else 'work/stag_corpse_r2');OUT.mkdir(parents=True,exist_ok=True)
files=[Path(__file__),ROOT/('assets_src/wolf_demo_r1/WOLF_DEMO.fbx' if wolf else 'assets_src/deer_demo_r1/DEER_DEMO.fbx')]
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);sc=bpy.context.scene;t=bpy.data.objects['RealisticWolf_TARGET' if wolf else 'RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticWolf_MESH' if wolf else 'RealisticDeer_BODY']
parts=[body]+[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Deer_Antler')]
def action(obj,a):
 obj.animation_data_create();obj.animation_data.use_nla=False;obj.animation_data.action=a
 if a and a.slots:obj.animation_data.action_slot=a.slots[0]
def minimum():
 dg=bpy.context.evaluated_depsgraph_get();return min((ev.matrix_world@v.co).z for o in parts for ev in [o.evaluated_get(dg)] for v in ev.data.vertices)
def basis(matrices):
 for p in t.pose.bones:p.matrix_basis=p.bone.convert_local_to_pose(matrices[p.name],p.bone.matrix_local,parent_matrix=matrices[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
def linear(a):
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
records=[]
if wolf:
 empty=bpy.data.objects.new('TAIL_GRAVITY_TARGET',None);sc.collection.objects.link(empty)
 con=t.pose.bones['Tail3'].constraints.new('IK');con.target=empty;con.chain_count=3;con.use_stretch=False;con.use_tail=True;con.iterations=128;con.influence=0
 for clip in ('DeathComplete','ArrowDeath'):
  original=bpy.data.actions['NATIVE_'+clip];action(t,original);action(root,bpy.data.actions['GROUND_'+clip]);rows=[]
  for j in range(int((original.frame_range[1]-1)*2)+1):
   f=1+j*.5;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   u=max(0,min(1,(f-(14 if clip=='DeathComplete' else 34))/19));u=u*u*(3-2*u)
   head=t.matrix_world@t.pose.bones['Tail1'].head;tip=t.matrix_world@t.pose.bones['Tail3'].tail
   back=t.matrix_world@t.pose.bones['Pelvis'].head-t.matrix_world@t.pose.bones['Chest'].head;back.z=0;back.normalize()
   length=sum(t.data.bones['Tail'+str(i)].length*t.matrix_world.to_scale().x for i in (1,2,3));goal=head+back*length*.82;goal.z=.065
   empty.location=tip.lerp(goal,u);con.influence=1;bpy.context.view_layer.update()
   rows.append((f,{p.name:p.matrix.copy() for p in t.pose.bones}));con.influence=0
  original.name='BEFORE_CORPSE_FINISH_'+clip;out=original.copy();out.name='NATIVE_'+clip;out.use_fake_user=True;action(t,out)
  for f,matrices in rows:
   basis(matrices)
   for name in ('Tail1','Tail2','Tail3'):
    p=t.pose.bones[name]
    for channel in ('location','rotation_quaternion','scale'):p.keyframe_insert(channel,frame=f,group=p.name)
  linear(out);checks=[]
  for f,_ in rows:
   sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();checks.append({'frame':f,'min_visible_z':minimum()})
  records.append({'clip':clip,'source':'Complete R7 fall and corpse; original-length three-tail target settling behind torso','checks':checks,'floor_status':'PASS_SAMPLED' if min(c['min_visible_z'] for c in checks)>=-.00401 else 'FAILED'})
 t.pose.bones['Tail3'].constraints.remove(con);bpy.data.objects.remove(empty,do_unlink=True)
else:
 original=bpy.data.actions['QT_TRANSFER_Death'];action(t,original);ground=bpy.data.actions['GROUND_Death'];action(root,ground);sc.frame_set(1);bpy.context.view_layer.update();headq=t.pose.bones['Head'].matrix.to_quaternion().copy()
 sampled=[];need=[];start,end=map(int,original.frame_range)
 for f in range(start,end+1):
  sc.frame_set(f);bpy.context.view_layer.update();sampled.append((f,{p.name:p.matrix.copy() for p in t.pose.bones},root.location.copy()))
 action(t,None);action(root,None)
 def pose(base,u):
  delta=headq@base['Head'].to_quaternion().inverted();desired={}
  for p in t.pose.bones:
   local=base[p.parent.name].inverted()@base[p.name] if p.parent else base[p.name]
   m=desired[p.parent.name]@local if p.parent else local.copy()
   if p.name in ('Neck1','Neck2','Neck3','Head'):
    weight={'Neck1':.25,'Neck2':.50,'Neck3':.75,'Head':1}[p.name]
    q=Quaternion().slerp(delta,u*weight)@base[p.name].to_quaternion();m=Matrix.LocRotScale(m.translation,q,Vector((1,1,1)))
   desired[p.name]=m
  basis(desired);bpy.context.view_layer.update();return minimum(),desired,delta.angle
 for f,base,z in sampled:
  root.location=z;choice=None
  for k in range(11):
   u=k/10;floor,m,angle=pose(base,u)
   if floor>=-.025:
    choice=(u,floor,angle);break
  if choice is None:choice=(1,*[pose(base,1)[i] for i in (0,2)])
  need.append(choice[0])
 # Conservative smooth envelope anticipates contact and avoids discrete search jumps.
 smooth=[max(need[max(0,i-2):min(len(need),i+3)]) for i in range(len(need))]
 for _ in range(3):smooth=[max(need[i],sum(smooth[max(0,i-1):min(len(smooth),i+2)])/len(smooth[max(0,i-1):min(len(smooth),i+2)])) for i in range(len(smooth))]
 rows=[]
 for i,(f,base,z) in enumerate(sampled):
  root.location=z;floor,m,angle=pose(base,smooth[i]);lift=max(0,.001-floor);rows.append((f,m,z+Vector((0,0,lift)),smooth[i],lift,angle))
 original.name='BEFORE_ANTLER_CONTACT_Death';out=original.copy();out.name='QT_TRANSFER_Death';out.use_fake_user=True;action(t,out)
 ground.name='BEFORE_ANTLER_CONTACT_GROUND_Death';g=ground.copy();g.name='GROUND_Death';g.use_fake_user=True;action(root,g)
 for f,m,z,u,lift,angle in rows:
  basis(m);root.location=z
  for p in t.pose.bones:
   if p.name in ('Neck1','Neck2','Neck3','Head') or any(a.name in ('Neck1','Neck2','Neck3','Head') for a in p.parent_recursive):
    for channel in ('location','rotation_quaternion','scale'):p.keyframe_insert(channel,frame=f,group=p.name)
  root.keyframe_insert('location',frame=f)
 linear(out);linear(g);checks=[]
 for j in range((end-start)*4+1):
  f=start+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();checks.append({'frame':f,'min_visible_z':minimum()})
 records.append({'clip':'Death','source':'Complete Quaternius stag fall; coupled neck chain holds rack toward standing orientation to clear floor','checks':checks,'target_weights':[{'frame':f,'blend':u,'additional_lift_m':lift,'head_delta_angle':angle} for f,m,z,u,lift,angle in rows],
  'floor_status':'PASS_SAMPLED' if min(c['min_visible_z'] for c in checks)>=-.00401 and max(r[4] for r in rows)<.04 else 'FAILED - excessive lift or floor penetration; do not promote'})
for r in records:print('CORPSE_FINISH',args.animal,r['clip'],r['floor_status'],min(c['min_visible_z'] for c in r['checks']),flush=True)
path=OUT/('wolf_native_r8.blend' if wolf else 'stag_corpse_r2.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
(OUT/'corpse_finish_r1.json').write_bytes((json.dumps({'status':'PROPOSED; all-angle full action and source-preservation review required','provenance':gate,'source_scene':source.relative_to(ROOT).as_posix(),'source_scene_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actions':records},indent=2)+'\n').encode())
