"""R6 wolf rest feasibility/bind correction and native death variants; full-body donor/4 paw targets.

The R4 sources remain untouched. Lie/stand motion is a bounded root target with
four original-length IK chains, not independent limb rotation keyframing.
All poses and props are retained for review; no atlas or installation.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
import numpy as np
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'work/wolf_demo_fit_r1';OUT=ROOT/'work/wolf_native_r7';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[Path(__file__),ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
source=BASE/'wolf_retarget_r4.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()=='830348bbfa980b7fb0d287cc7ce5a444ff519d5c697c390db54439ecdf9ed7a5'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
t=bpy.data.objects['RealisticWolf_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH'];root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene
bind_matrix=t.matrix_world.copy()
def action(obj,a):
 obj.animation_data_create();obj.animation_data.use_nla=False;obj.animation_data.action=a
 if a and a.slots:obj.animation_data.action_slot=a.slots[0]
def linear(a):
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
def sample(clip,f):
 action(t,bpy.data.actions['QT_TRANSFER_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 return {p.name:(p.location.copy(),p.rotation_quaternion.copy(),p.scale.copy()) for p in t.pose.bones},root.location.copy()
def assign(pose):
 for name,(loc,rot,scale) in pose.items():p=t.pose.bones[name];p.location=loc;p.rotation_quaternion=rot;p.scale=scale
def blend(a,b,u):return {n:(a[n][0].lerp(b[n][0],u),a[n][1].slerp(b[n][1],u),a[n][2].lerp(b[n][2],u)) for n in a}
def key(f):
 for p in t.pose.bones:
  for channel in ('location','rotation_quaternion','scale'):p.keyframe_insert(channel,frame=f,group=p.name)
 root.keyframe_insert('location',frame=f)
def new(clip):
 a=bpy.data.actions.new('NATIVE_'+clip);a.use_fake_user=True;g=bpy.data.actions.new('GROUND_'+clip);g.use_fake_user=True;action(t,a);action(root,g);return a,g
# Coordinate/skin preservation signature and a diagnostic rest-edge subset.
coords=np.array([tuple(mesh.matrix_world@v.co) for v in mesh.data.vertices]);edges=np.array([tuple(e.vertices) for e in mesh.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
reports=[]
# Full-body hit response followed by the complete sourced fall and corpse hold.
death=[sample('Death',f) for f in range(1,34)];hit=[sample('Idle_HitReact_Right',f) for f in range(1,22)]
for clip in ('DeathComplete','ArrowDeath'):
 frames=death+[death[-1]]*30 if clip=='DeathComplete' else hit[:12]+[(blend(hit[11][0],death[0][0],u),hit[11][1].lerp(death[0][1],u)) for u in [i/8 for i in range(1,9)]]+death[1:]+[death[-1]]*30
 a,g=new(clip)
 for f,(pose,z) in enumerate(frames,1):assign(pose);root.location=z;key(f)
 linear(a);linear(g);reports.append({'clip':clip,'frames':len(frames),'source':'R4 whole-body Quaternius Death; ArrowDeath adds full-body right hit reaction and 8-frame pose join','corpse_hold_frames':30})
# Rest: fixed feet, preserved baseline anatomy and source-backed subtle breathing.
initial,z=sample('Idle',1);startfeet={f'Leg{part}{side}3':t.matrix_world@t.pose.bones[f'Leg{part}{side}3'].tail for side in ('L','R') for part in ('F','B')}
bodygroups={mesh.vertex_groups[n].index for n in ('Pelvis','Spine1','Spine2','Chest')}
ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());bodypoints=[ev.matrix_world@ev.data.vertices[v.index].co for v in mesh.data.vertices if sum(g.weight for g in v.groups if g.group in bodygroups)>.8]
assert len(bodypoints)>100
lower=max(0,min(p.z for p in bodypoints)-.12);assert .3<lower<.7
limbs=[]
for side in ('L','R'):
 for part in ('F','B'):
  bone=f'Leg{part}{side}3';empty=bpy.data.objects.new('REST_PAW_'+bone,None);sc.collection.objects.link(empty)
  owner=bone[:-1]+'2' if part=='F' else bone
  con=t.pose.bones[owner].constraints.new('IK');con.target=empty;con.chain_count=2 if part=='F' else 3;con.use_tail=True;con.use_stretch=False;con.iterations=128;con.influence=0
  end=startfeet[bone]+Vector((0,-.18 if part=='F' else .02,0));limbs.append((bone,empty,con,startfeet[bone],end))
initial_fore={bone:(t.pose.bones[bone].matrix.to_quaternion().copy(),t.matrix_world@t.pose.bones[bone].tail-t.matrix_world@t.pose.bones[bone].head) for bone,empty,con,start,end in limbs if bone[3]=='F'}
poses={};footerrors=[]
idle=[sample('Idle',f) for f in range(1,102)]
for clip,count in [('LieDown',61),('LyingIdle',101)]:
 action(t,None);action(root,None)
 for *_,con,start,end in limbs:con.influence=1
 rows=[]
 for f in range(1,count+1):
  u=(f-1)/(count-1);u=u*u*(3-2*u) if clip=='LieDown' else 1
  pose=initial if clip=='LieDown' else blend(initial,idle[f-1][0],.18)
  assign(pose);root.location=(0,0,z.z-lower*u)
  shafts={}
  for bone,empty,con,start,end in limbs:
   goal=start.lerp(end,u)
   if bone in initial_fore:
    q,v=initial_fore[bone];terminal=Vector((0,-1,-.07)).normalized()*v.length
    shaft=v.normalized().lerp(terminal.normalized(),u).normalized()*v.length;shafts[bone]=shaft
    empty.location=goal-shaft
   else:empty.location=goal
  bpy.context.view_layer.update()
  # Orient the short carpal link as part of each paw target; its length is fixed.
  matrices={p.name:p.matrix.copy() for p in t.pose.bones}
  for bone,shaft in shafts.items():
   p=t.pose.bones[bone];q,v=initial_fore[bone];worldq=t.matrix_world.to_quaternion()
   delta=worldq.inverted()@v.rotation_difference(shaft)@worldq
   desired=Matrix.LocRotScale(matrices[p.name].translation,delta@q,Vector((1,1,1)))
   p.matrix_basis=p.bone.convert_local_to_pose(desired,p.bone.matrix_local,parent_matrix=matrices[p.parent.name],parent_matrix_local=p.parent.bone.matrix_local,invert=True)
  bpy.context.view_layer.update()
  # Keep the original paw orientation while its three-joint chain solves position.
  matrices={p.name:p.matrix.copy() for p in t.pose.bones}
  for bone,empty,con,start,end in limbs:
   ankle=bone[:-1]+'Ankle';p=t.pose.bones[ankle]
   baseline=t.data.bones[ankle].matrix_local.to_quaternion()
   m=Matrix.LocRotScale(matrices[ankle].translation,baseline,Vector((1,1,1)))
   p.matrix_basis=p.bone.convert_local_to_pose(m,p.bone.matrix_local,parent_matrix=matrices[p.parent.name],parent_matrix_local=p.parent.bone.matrix_local,invert=True)
  bpy.context.view_layer.update()
  matrices={p.name:p.matrix.copy() for p in t.pose.bones};error=max((t.matrix_world@t.pose.bones[bone].tail-start.lerp(end,u)).length for bone,empty,con,start,end in limbs)
  footerrors.append({'clip':clip,'frame':f,'max_target_error_m':error})
  rows.append((f,matrices,root.location.copy()))
 for *_,con,start,end in limbs:con.influence=0
 a,g=new(clip)
 for f,matrices,zpos in rows:
  for p in t.pose.bones:
   p.matrix_basis=p.bone.convert_local_to_pose(matrices[p.name],p.bone.matrix_local,parent_matrix=matrices[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
  root.location=zpos;key(f)
 linear(a);linear(g);poses[clip]=rows
 reports.append({'clip':clip,'frames':count,'source':'R4 Quaternius full-body Idle, bounded shared body target and four paw targets; fore carpal orientation solved with two-bone elbow IK','body_lowering_m':lower,'max_paw_target_error_m':max(r['max_target_error_m'] for r in footerrors if r['clip']==clip)})
for bone,empty,con,start,end in limbs:t.pose.bones[bone[:-1]+'2' if bone[3]=='F' else bone].constraints.remove(con);bpy.data.objects.remove(empty,do_unlink=True)
# Exact reverse transition, separately named, rather than a pop back to standing.
a,g=new('Rise')
for i,(_,matrices,zpos) in enumerate(reversed(poses['LieDown']),1):
 for p in t.pose.bones:p.matrix_basis=p.bone.convert_local_to_pose(matrices[p.name],p.bone.matrix_local,parent_matrix=matrices[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
 root.location=zpos;key(i)
linear(a);linear(g);reports.append({'clip':'Rise','frames':61,'source':'Exact reverse of full LieDown transition'})
# Small original 3D arrow: bind directly to Chest skin coordinates, no per-frame hand masks.
def material(name,color,rough=.7):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;return m
wood=material('Arrow_Wood',(.20,.12,.05));feather=material('Arrow_Fletching',(.65,.62,.53))
verts=[];faces=[];slots=[]
origin=Vector((.16,-.52,.78));axis=Vector((1,.25,.22)).normalized();up=axis.cross(Vector((0,0,1))).normalized();side=axis.cross(up)
for i,zpos in enumerate((0,.22)):
 for j in range(8):verts.append(origin+axis*zpos+(up*math.cos(j*math.tau/8)+side*math.sin(j*math.tau/8))*.004)
for j in range(8):faces.append((j,(j+1)%8,8+(j+1)%8,8+j));slots.append(0)
for wing in (up,side):
 base=len(verts);verts.extend([origin+axis*.16,origin+axis*.16+wing*.018,origin+axis*.22+wing*.01,origin+axis*.22]);faces.append(tuple(range(base,base+4)));slots.append(1)
data=bpy.data.meshes.new('Chest_Arrow_mesh');data.from_pydata([bind_matrix.inverted()@p for p in verts],[],faces);data.materials.append(wood);data.materials.append(feather)
arrow=bpy.data.objects.new('Chest_Arrow',data);sc.collection.objects.link(arrow);arrow.parent=t;arrow.matrix_parent_inverse=Matrix.Identity(4);arrow.matrix_basis=Matrix.Identity(4)
group=arrow.vertex_groups.new(name='Chest');group.add(list(range(len(verts))),1,'REPLACE');mod=arrow.modifiers.new('Chest rigid skin','ARMATURE');mod.object=t
for p,slot in zip(data.polygons,slots):p.material_index=slot
# Ground-only original irregular pool; native pixels were reference, not copied.
poolverts=[(0,0,0)]+[(math.cos(i*math.tau/32)*(.18+.015*math.sin(i*2.3)),math.sin(i*math.tau/32)*(.14+.014*math.cos(i*1.7)),0) for i in range(32)]
data=bpy.data.meshes.new('Corpse_Pool_mesh');data.from_pydata(poolverts,[],[(0,i+1,(i+1)%32+1) for i in range(32)]);data.materials.append(material('Corpse_pool_blood',(.18,.006,.009),.58));pool=bpy.data.objects.new('Corpse_Pool',data);sc.collection.objects.link(pool);pool.location=(.07,.03,.003)
for clip,count in [('DeathComplete',63),('ArrowDeath',82),('LieDown',61),('LyingIdle',101),('Rise',61)]:
 aa=bpy.data.actions.new('ARROW_'+clip);aa.use_fake_user=True;action(arrow,aa);pp=bpy.data.actions.new('POOL_'+clip);pp.use_fake_user=True;action(pool,pp)
 if clip in ('DeathComplete','ArrowDeath'):
  action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);sc.frame_set(count);bpy.context.view_layer.update()
  center=(t.matrix_world@t.pose.bones['Chest'].head+t.matrix_world@t.pose.bones['Pelvis'].head)*.5
  pool.location=(center.x,center.y,.003)
 else:pool.location=(0,0,.003)
 for f in range(1,count+1):
  pool.keyframe_insert('location',frame=f)
  arrow.hide_render=clip!='ArrowDeath' or f<8;arrow.keyframe_insert('hide_render',frame=f)
  deathstate=clip in ('DeathComplete','ArrowDeath');u=max(0,min(1,(f-(count-30))/12)) if deathstate else 0
  pool.hide_render=not deathstate or u<=0;pool.scale=(max(.001,u),)*3;pool.keyframe_insert('hide_render',frame=f);pool.keyframe_insert('scale',frame=f)
 linear(pp)
# Reopen-based preservation is handled by audit/review; these are actual evaluated checks.
for record in reports:
 clip=record['clip'];action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);checks=[]
 for j in range((record['frames']-1)*2+1):
  f=1+j*.5;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert xyz.shape==(8447,3) and np.isfinite(xyz).all()
  stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
  checks.append({'frame':f,'min_z':float(xyz[:,2].min()),'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch.max())})
 record['checks']=checks
 record['geometry_status']='PASS_SAMPLED' if min(q['min_z'] for q in checks)>=-.00401 and max(q['edge_stretch_p95'] for q in checks)<1.5 else 'FAILED - preserve trial, do not promote'
 print('WOLF_NATIVE',clip,record['geometry_status'],min(q['min_z'] for q in checks),max(q['edge_stretch_max'] for q in checks),flush=True)
action(t,bpy.data.actions['NATIVE_LyingIdle']);action(root,bpy.data.actions['GROUND_LyingIdle']);action(arrow,bpy.data.actions['ARROW_LyingIdle']);action(pool,bpy.data.actions['POOL_LyingIdle']);sc.frame_set(1);sc.frame_start=1;sc.frame_end=101
path=OUT/'wolf_native_r7.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
(OUT/'native_states_r7.json').write_bytes((json.dumps({'status':'PROPOSED; numerical diagnostics are not visual/author approval','provenance':gate,'source_scene_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'paw_checks':footerrors,'actions':reports,'arrow_length_m':.22,'arrow_bone':'Chest','note':'Native slot routing/cadence remains unverified; no atlas or install'},indent=2)+'\n').encode())
