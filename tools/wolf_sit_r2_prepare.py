"""Separate canine sitting candidate from complete credited bear motion. No exports."""
from pathlib import Path
import bpy, sys, json, hashlib, math, ast
import numpy as np
from mathutils import Vector, Matrix, Quaternion
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'work/wolf_sit_r2'; OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools')); from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
helper=ROOT/'tools/animal_death_effects_r1_prepare.py'
tree=ast.parse(helper.read_text(encoding='utf-8')); exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),str(helper),'exec'))
inputs=[Path(__file__),helper]+[p for folder in ('wolf_demo_r1','bear_wildmesh_r1','animals_quaternius') for p in (ROOT/'assets_src'/folder).rglob('*') if p.is_file()]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
src=ROOT/'work/wolf_rest_r16/wolf_rest_r16.blend'; assert sha(src)=='623b1a9aa7636a1f083b2a66576e0cc062ae36036fcd881d85b854c2174095bc'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene; t=bpy.data.objects['RealisticWolf_TARGET']; mesh=bpy.data.objects['RealisticWolf_MESH']; root=bpy.data.objects['CONTACT_ROOT']
names=list(bpy.data.objects.keys()); protected=geometry(names); original={a.name:tracks(a) for a in bpy.data.actions}
for name in ('Chest_Arrow','Corpse_Pool'):
 if name in bpy.data.objects: action(bpy.data.objects[name],None); bpy.data.objects[name].hide_render=True
action(t,bpy.data.actions['QT_TRANSFER_Idle']); action(root,bpy.data.actions['GROUND_Idle']); sc.frame_set(1); bpy.context.view_layer.update()
standing={p.name:p.matrix_basis.copy() for p in t.pose.bones}; stand_m={p.name:p.matrix.copy() for p in t.pose.bones}; tw=t.matrix_world.copy(); tq=tw.to_quaternion(); T={b.name:b.matrix_local.copy() for b in t.data.bones}
standing_paws={f'Leg{part}{side}3':tw@t.pose.bones[f'Leg{part}{side}3'].tail for part in ('F','B') for side in ('L','R')}
s=bpy.data.objects['BearRest_SOURCE']; sw=s.matrix_world.copy(); sq=sw.to_quaternion(); S={b.name:b.matrix_local.copy() for b in s.data.bones}
source_actions={a.name.split('|')[1]:a for a in bpy.data.actions if a.name.startswith('RigRoot|')}
action(s,source_actions['Trans_Stand_to_Sitting']); sc.frame_set(1); bpy.context.view_layer.update(); ref={p.name:p.matrix.copy() for p in s.pose.bones}
ratio=(tw@T['Pelvis'].translation).z/(sw@S['RigPelvis'].translation).z
mapping={'Pelvis':'RigPelvis','Spine1':'RigSpine1','Spine2':'RigSpine2','Chest':'RigChest','Neck1':'RigNeck1','Neck2':'RigNeck2','Neck3':'RigNeck2','Head':'RigHead','Tail1':'RigTail1','Tail2':'RigTail2','Tail3':'RigTail2'}
for side in ('L','R'):
 for part in ('F','B'):
  for i in (1,2,3):mapping[f'Leg{part}{side}{i}']=f'Rig{side}{part}Leg{min(i,2)}'
  mapping[f'Leg{part}{side}Ankle']=f'Rig{side}{part}LegAnkle'
  if part=='F':mapping[f'Leg{part}{side}Collarbone']=f'Rig{side}{part}LegCollarbone'
def basis(m):
 for p in t.pose.bones:p.matrix_basis=p.bone.convert_local_to_pose(m[p.name],p.bone.matrix_local,parent_matrix=m[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
def snap():return {p.name:p.matrix_basis.copy() for p in t.pose.bones}
def apply(m):
 for p in t.pose.bones:p.matrix_basis=m[p.name]
def mix(a,b,u):
 result={}
 for n in a:
  la,qa,sa=a[n].decompose();lb,qb,sb=b[n].decompose();result[n]=Matrix.LocRotScale(la.lerp(lb,u),qa.slerp(qb,u),sa.lerp(sb,u))
 return result
limbs=[]
for part in ('F','B'):
 for side in ('L','R'):
  n=f'Leg{part}{side}3';sn=f'Rig{side}{part}LegAnkle';e=bpy.data.objects.new('SIT_PAW_'+n,None);sc.collection.objects.link(e);c=t.pose.bones[n].constraints.new('IK');c.target=e;c.chain_count=3;c.use_tail=True;c.use_stretch=False;c.iterations=128;c.influence=0;limbs.append((n,sn,e,c))
rows={}; donor_keys={'SitDown':'Trans_Stand_to_Sitting','SittingIdle':'Sitting_Breathing_01','SitRise':'Trans_Sitting_to_Stand'}
for name,key in donor_keys.items():
 action(s,source_actions[key]);action(t,None);action(root,None);root.location=(0,0,0);frames=[]
 for f in range(int(source_actions[key].frame_range[0]),int(source_actions[key].frame_range[1])+1):
  sc.frame_set(f);bpy.context.view_layer.update();desired={}
  for p in t.pose.bones:
   loc=(desired[p.parent.name]@stand_m[p.parent.name].inverted()@stand_m[p.name]).translation if p.parent else stand_m[p.name].translation.copy()
   inherited=desired[p.parent.name].to_quaternion()@stand_m[p.parent.name].to_quaternion().inverted()@stand_m[p.name].to_quaternion() if p.parent else stand_m[p.name].to_quaternion()
   rot=inherited
   if p.name in mapping:
    sn=mapping[p.name];delta=tq.inverted()@sq@(s.pose.bones[sn].matrix.to_quaternion()@ref[sn].to_quaternion().inverted())@sq.inverted()@tq
    # A canid sits with its forepaws supported, rather than balancing upright like this donor.
    if p.name in ('Pelvis','Spine1','Spine2','Chest'):delta=Quaternion().slerp(delta,.45)
    rot=delta@stand_m[p.name].to_quaternion()
    if p.name=='Pelvis':loc+=tw.inverted().to_3x3()@((sw@s.pose.bones[sn].matrix.translation-sw@ref[sn].translation)*ratio)
    if p.name in ('Neck1','Neck2','Neck3','Head'):rot=Quaternion().slerp(delta,.35)@stand_m[p.name].to_quaternion()
   if p.name.endswith('Ankle'):rot=stand_m[p.name].to_quaternion()
   if p.name in ('Tail1','Tail2','Tail3'):
    drop=(sw@ref['RigPelvis'].translation).z-(sw@s.pose.bones['RigPelvis'].matrix.translation).z
    u=min(1,max(0,drop*ratio/.65));u=u*u*(3-2*u)
    direction=tq.inverted()@Vector(({'Tail1':.12,'Tail2':.08,'Tail3':-.08}[p.name],1,{'Tail1':-.05,'Tail2':0,'Tail3':.01}[p.name])).normalized()
    old=stand_m[p.name].to_quaternion();tailrot=(old@Vector((0,1,0))).rotation_difference(direction)@old;rot=old.slerp(tailrot,u)
   desired[p.name]=Matrix.LocRotScale(loc,rot,Vector((1,1,1)))
  basis(desired)
  for n,sn,e,c in limbs:
   displacement=(sw@s.pose.bones[sn].head-sw@ref[sn].translation)*ratio
   e.location=standing_paws[n]+(Vector((0,0,0)) if 'LegF' in n else displacement);c.influence=1
  bpy.context.view_layer.update();m={p.name:p.matrix.copy() for p in t.pose.bones};errors={n:(tw@t.pose.bones[n].tail-e.location).length for n,sn,e,c in limbs}
  for _,_,_,c in limbs:c.influence=0
  basis(m)
  for p in t.pose.bones:p.scale=(1,1,1);p.rotation_quaternion.normalize()
  frames.append((snap(),{'source_frame':f,'source_action':source_actions[key].name,'paw_errors':errors}))
 rows[name]=frames
for n,sn,e,c in limbs:t.pose.bones[n].constraints.remove(c);bpy.data.objects.remove(e,do_unlink=True)
def join(a,b,count):return [(mix(a,b,(i/count)**2*(3-2*i/count)),{'source':'complete-pose join'}) for i in range(1,count+1)]
rows['SitDown']=[(standing,{'source':'protected standing'})]+rows['SitDown']+join(rows['SitDown'][-1][0],rows['SittingIdle'][0][0],12)
rows['SitRise']=[(rows['SittingIdle'][-1][0],{'source':'seated end'})]+join(rows['SittingIdle'][-1][0],rows['SitRise'][0][0],12)+rows['SitRise']+join(rows['SitRise'][-1][0],standing,12)
reports=[]
for name,frames in rows.items():
 assert 'NATIVE_'+name not in bpy.data.actions
 a=bpy.data.actions.new('NATIVE_'+name);g=bpy.data.actions.new('GROUND_'+name);a.use_fake_user=g.use_fake_user=True;action(t,a);action(root,g);previous={};checks=[]
 for f,(m,info) in enumerate(frames,1):
  apply(m)
  for p in t.pose.bones:p.scale=(1,1,1);p.rotation_quaternion.normalize()
  root.location=(0,0,0);bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());rawmin=min((ev.matrix_world@v.co).z for v in ev.data.vertices);root.location.z=.001-rawmin
  for p in t.pose.bones:
   p.rotation_mode='QUATERNION';q=p.rotation_quaternion
   if p.name in previous and previous[p.name].dot(q)<0:q.negate()
   previous[p.name]=q.copy()
   for ch in ('location','rotation_quaternion','scale'):p.keyframe_insert(ch,frame=f,group=p.name)
  root.keyframe_insert('location',frame=f);checks.append({'frame':f,'root_floor_adjustment':root.location.z,**info})
 for act in (a,g):
  for l in act.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
 reports.append({'clip':name,'source_clip':donor_keys[name],'frames':len(frames),'checks':checks})
action(t,bpy.data.actions['NATIVE_SittingIdle']);action(root,bpy.data.actions['GROUND_SittingIdle']);sc.frame_set(1);sc.frame_start=1;sc.frame_end=len(rows['SittingIdle']);sc.render.fps=30
assert geometry(names)==protected;assert all(tracks(bpy.data.actions[n])==h for n,h in original.items())
path=OUT/'wolf_sit_r2.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
(OUT/'prepare.json').write_text(json.dumps({'status':'PROPOSED; source adaptation, anatomy/contact review pending','source_scene':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':sha(path),'original_objects':names,'protected_geometry':protected,'original_actions':original,'mapping':mapping,'ratio':ratio,'actions':reports,'provenance':gate},indent=2)+'\n',encoding='utf-8')
print('WOLF_SIT_CANDIDATE',str(path),flush=True)
