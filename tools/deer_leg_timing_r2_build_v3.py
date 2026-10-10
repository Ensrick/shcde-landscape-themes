"""Isolated donor-driven forelimb candidate. Preserve original skin and full-body clips.

Constrain the metacarpal to a reachable cone, solve the humerus/radius in the
same anatomical bend plane throughout, retain source hoof rotation. Dense
quarter-frame keys prevent the former three-link IK branch switching.
No production/game writes. Complete standing/gait scope; preserve rests separately.
"""
from pathlib import Path
import bpy, json, sys, hashlib, math, argparse
from mathutils import Vector, Matrix, Quaternion
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in [Path(__file__),ROOT/'assets_src/deer_demo_r1/DEER_DEMO.fbx',ROOT/'assets_src/animals_quaternius/Deer.fbx']}})
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['deer','stag'],required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);animal=args.animal
OUT=ROOT/'work/deer_leg_timing_r2'/animal/'candidate_v3';assert not OUT.exists();OUT.mkdir(parents=True)
scene=ROOT/f'work/animal_death_effects_r1/{animal}_death_effects_r1.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
sc=bpy.context.scene;t=bpy.data.objects['RealisticDeer_TARGET'];s=bpy.data.objects['QuaterniusDeer_SOURCE'];root=bpy.data.objects['CONTACT_ROOT'];mesh=bpy.data.objects['RealisticDeer_BODY'];s.hide_set(False)
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def curves(a):return [f for l in a.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
def fingerprint():
 return hashlib.sha256(json.dumps({'v':[list(v.co) for v in mesh.data.vertices],'p':[list(p.vertices) for p in mesh.data.polygons],'uv':[list(v.uv) for l in mesh.data.uv_layers for v in l.data],'w':[[(g.group,g.weight) for g in v.groups] for v in mesh.data.vertices],'bones':[(b.name,list(b.head_local),list(b.tail_local),b.parent.name if b.parent else None) for b in t.data.bones]},separators=(',',':')).encode()).hexdigest()
protected=fingerprint();existing={a.name:sha_action for a in [] for sha_action in []}
def act_sig(a):return hashlib.sha256(json.dumps([(f.data_path,f.array_index,[(list(k.co),k.interpolation,list(k.handle_left),list(k.handle_right)) for k in f.keyframe_points]) for f in curves(a)],separators=(',',':')).encode()).hexdigest()
existing={a.name:act_sig(a) for a in bpy.data.actions}
rest={b.name:b.matrix_local.copy() for b in t.data.bones}
assign(root,None);root.location=(0,0,0);bpy.context.view_layer.update()
tw=t.matrix_world.copy();sw=s.matrix_world.copy();inv=tw.inverted()
ratio=(tw@rest['Pelvis'].translation).z/(sw@s.data.bones['Back'].head_local).z
limbs={}
for side in ('L','R'):
 names=[f'LegF{side}{i}' for i in (1,2,3)]+[f'LegF{side}Ankle']
 limbs[side]={'names':names,'lengths':[(tw.to_3x3()@(t.data.bones[n].tail_local-t.data.bones[n].head_local)).length for n in names[:3]],'ankle':tw@t.data.bones[names[-1]].head_local,'donor_ankle':sw@s.data.bones[f'IKFrontLeg.{side}'].head_local,'lower_rest_q':(sw@s.data.bones[f'FrontLowerLeg.{side}'].matrix_local).to_quaternion(),'third_rest_v':(tw.to_3x3()@(t.data.bones[names[2]].tail_local-t.data.bones[names[2]].head_local)).normalized()}
def pose_rot(name,head,tail):
 b=t.data.bones[name];q=(tw@rest[name]).to_quaternion();rv=(tw.to_3x3()@(b.tail_local-b.head_local)).normalized();q=rv.rotation_difference((tail-head).normalized())@q
 return inv@Matrix.LocRotScale(head,q,Vector((tw.to_scale().x,)*3))
reports=[]
for clip in ('Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating'):
 original=bpy.data.actions['QT_TRANSFER_'+clip];src=bpy.data.actions['AnimalArmature|'+clip];assign(s,src);assign(root,None);root.location=(0,0,0)
 candidate=original.copy();candidate.name='FORELEG_STABLE_'+clip;candidate.use_fake_user=True
 changed={n for info in limbs.values() for n in info['names']}
 for f in list(curves(candidate)):
  if any(f.data_path==f'pose.bones["{n}"].rotation_quaternion' for n in changed):
   for l in candidate.layers:
    for st in l.strips:
     for bag in st.channelbags:
      if f in list(bag.fcurves):bag.fcurves.remove(f)
 first,last=map(float,original.frame_range);bakes=[];checks=[];lastq={};baseline_lifts={}
 for j in range(round((last-first)*4)+1):
  frame=first+j*.25;assign(t,original);sc.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update();matrices={p.name:p.matrix.copy() for p in t.pose.bones};ev0=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());baseline_lifts[frame]=max(0,.001-min((ev0.matrix_world@v.co).z for v in ev0.data.vertices));row={'frame':frame,'sides':{}}
  for side,info in limbs.items():
   n1,n2,n3,na=info['names'];l1,l2,l3=info['lengths'];shoulder=tw@matrices[n1].translation;ankle=info['ankle']+((sw@s.pose.bones[f'IKFrontLeg.{side}'].head)-info['donor_ankle'])*ratio
   donor_goal=ankle.copy();reach=l1+l2+l3-.006
   if (ankle-shoulder).length>reach:ankle=shoulder+(ankle-shoulder).normalized()*reach
   target_error=(ankle-donor_goal).length;assert target_error<.06,(clip,frame,side,'source target outside calibrated reach',target_error)
   delta=(sw@s.pose.bones[f'FrontLowerLeg.{side}'].matrix).to_quaternion()@info['lower_rest_q'].inverted();v=(delta@info['third_rest_v']).normalized();d=ankle-shoulder;distance=d.length;axis=d.normalized();maxreach=l1+l2-.003
   threshold=(distance*distance+l3*l3-maxreach*maxreach)/(2*distance*l3)
   assert threshold<1,(clip,frame,side,'unreachable total length',threshold)
   if v.dot(axis)<threshold:
    perpendicular=v-axis*v.dot(axis)
    if perpendicular.length<1e-8:perpendicular=Vector((0,1,0))-axis*axis.y
    perpendicular.normalize();v=axis*threshold+perpendicular*math.sqrt(max(0,1-threshold**2))
   carpal=ankle-v*l3;dc=carpal-shoulder;dist=dc.length;axis2=dc.normalized();assert abs(l1-l2)+1e-5<dist<l1+l2
   along=(l1*l1-l2*l2+dist*dist)/(2*dist);height=math.sqrt(max(0,l1*l1-along*along))
   # Deer elbows stay caudal (positive Y), not the arbitrary old IK branch.
   bend=Vector((0,1,0))-axis2*axis2.y;assert bend.length>.1;bend.normalize();elbow=shoulder+axis2*along+bend*height
   for name,h,ta in ((n1,shoulder,elbow),(n2,elbow,carpal),(n3,carpal,ankle)):matrices[name]=pose_rot(name,h,ta)
   # Preserve the original source-aligned world hoof orientation, not broken parent twist.
   foot=bpy.data.objects['QuaterniusDeer_SOURCE'].pose.bones[f'FF.{side}'];footrest=s.data.bones[f'FF.{side}'].matrix_local
   footdelta=(sw@foot.matrix).to_quaternion()@(sw@footrest).to_quaternion().inverted();footdelta.normalize()
   if footdelta.w<0:footdelta.negate()
   # Cartoon donor paw rotation is reduced for the much smaller realistic hoof.
   # Retain source temporal pattern; this is an art amplitude, not clinical ROM.
   footq=Quaternion((1,0,0,0)).slerp(footdelta,.30)@(tw@rest[na]).to_quaternion()
   matrices[na]=inv@Matrix.LocRotScale(ankle,footq,Vector((tw.to_scale().x,)*3))
   row['sides'][side]={'shoulder':list(shoulder),'elbow':list(elbow),'carpal':list(carpal),'ankle':list(ankle),'donor_target_projection_m':target_error,'reach_cone_cos':threshold,'upper_lower_angle_deg':math.degrees((elbow-shoulder).angle(carpal-elbow))}
  qrow={}
  for name in changed:
   p=t.pose.bones[name];basis=p.bone.convert_local_to_pose(matrices[name],rest[name],parent_matrix=matrices[p.parent.name],parent_matrix_local=rest[p.parent.name],invert=True);q=basis.to_quaternion()
   if name in lastq and q.dot(lastq[name])<0:q.negate()
   lastq[name]=q.copy();qrow[name]=q.copy()
  bakes.append((frame,qrow));checks.append(row)
 assign(t,candidate)
 for frame,qs in bakes:
  for name,q in qs.items():
   p=t.pose.bones[name];p.rotation_quaternion=q;p.keyframe_insert('rotation_quaternion',frame=frame,group=name)
 for f in curves(candidate):
  if any(f.data_path==f'pose.bones["{n}"].rotation_quaternion' for n in changed):
   for k in f.keyframe_points:k.interpolation='LINEAR'
 ground=bpy.data.actions.new('FORELEG_GROUND_'+clip);ground.use_fake_user=True;assign(root,ground);geometry=[]
 for j in range(round((last-first)*4)+1):
  frame=first+j*.25;sc.frame_set(int(frame),subframe=frame-int(frame));root.location=(0,0,0);bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());zmin=min((ev.matrix_world@v.co).z for v in ev.data.vertices);lift=max(0,.001-zmin);assert lift<=max(.12,baseline_lifts[frame]+.03),(clip,frame,'new floor correction exceeds preserved body baseline',lift,baseline_lifts[frame])
  root.location.z=lift;root.keyframe_insert('location',frame=frame);geometry.append({'frame':frame,'floor_lift_m':lift,'original_body_floor_lift_m':baseline_lifts[frame]})
 for f in curves(ground):
  for k in f.keyframe_points:k.interpolation='LINEAR'
 # Independent eighth-frame checks between the bake keys.
 samples=[];length_errors=[];rotation_steps=[];last_points=None;last_rot=None;floor_min=100;prev_velocity=None;accelerations=[]
 for j in range(round((last-first)*8)+1):
  frame=first+j*.125;sc.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update();pts={side:list(t.matrix_world@t.pose.bones[info['names'][-1]].head) for side,info in limbs.items()};samples.append({'frame':frame,'ankles':pts,'root_z':root.location.z})
  rs={n:t.pose.bones[n].rotation_quaternion.copy() for n in changed}
  if last_rot:rotation_steps.extend(math.degrees(rs[n].rotation_difference(last_rot[n]).angle) for n in changed)
  last_rot=rs
  for side,info in limbs.items():
   for n,L in zip(info['names'][:3],info['lengths']):length_errors.append(abs((t.matrix_world.to_3x3()@(t.pose.bones[n].tail-t.pose.bones[n].head)).length-L))
  ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());floor_min=min(floor_min,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
 assert max(length_errors)<.00005 and floor_min>-.001
 velocities=[{'frame':b['frame'],'left_z_speed':(b['ankles']['L'][2]-a['ankles']['L'][2])*240,'right_z_speed':(b['ankles']['R'][2]-a['ankles']['R'][2])*240} for a,b in zip(samples,samples[1:])]
 reports.append({'clip':clip,'source':src.name,'candidate_action':candidate.name,'candidate_ground':ground.name,'range':[first,last],'solve_checks':checks,'floor':geometry,'samples':samples,'max_length_error_m':max(length_errors),'minimum_skin_height_m':floor_min,'max_rotation_step_deg_per_eighth_frame':max(rotation_steps),'max_downward_ankle_speed_m_s':min(min(v['left_z_speed'],v['right_z_speed']) for v in velocities)})
 print('STABLE_FORELEG',clip,'max_rotation_step',max(rotation_steps),'floor_min',floor_min,'max_down',reports[-1]['max_downward_ankle_speed_m_s'],flush=True)
assert fingerprint()==protected
assert all(act_sig(bpy.data.actions[n])==sig for n,sig in existing.items()),'protected original action changed'
assign(t,bpy.data.actions['FORELEG_STABLE_Idle']);assign(root,bpy.data.actions['FORELEG_GROUND_Idle']);assign(s,None);s.hide_set(True);sc.frame_set(1)
path=OUT/(animal+'_foreleg_stable_r2.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
(OUT/'candidate_report.json').write_bytes((json.dumps({'status':'PROPOSED standing/gait forelegs; rest preserved separately; no installation or author acceptance','animal':animal,'provenance':gate,'source_scene':scene.relative_to(ROOT).as_posix(),'source_sha256':sha(scene),'candidate_scene':path.relative_to(ROOT).as_posix(),'candidate_sha256':sha(path),'protected_mesh_rest_signature':protected,'protected_action_count':len(existing),'source_motion_scale':ratio,'actions':reports},indent=2)+'\n').encode())
