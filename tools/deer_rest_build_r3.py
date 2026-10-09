"""Coupled four-limb cervid kneel/rest/rise prototype over protected full Idle.

No mesh, skin, finger/toe or rest-skeleton edits. Native-length IK derives all
four limbs from contact targets and folded carpal/hock seeds, not bone scaling.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector,Matrix,Quaternion
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})

def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def smooth(v):
 v=max(0,min(1,v));return v*v*v*(v*(v*6-15)+10)
def basis(t,m):
 for p in t.pose.bones:
  p.matrix_basis=p.bone.convert_local_to_pose(m[p.name],p.bone.matrix_local,parent_matrix=m[p.parent.name] if p.parent else Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else Matrix.Identity(4),invert=True)
def linear(a):
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
(ROOT/'work/deer_rest_r3').mkdir(parents=True,exist_ok=True)
records=[]
for animal,src,sha in [('deer','work/deer_demo_fit_r1/deer_fit_r1.blend','9d64c364b3ed46349d4293be2ead59af7f67db78b40a5455a549db60fdfc7787'),('stag','work/stag_corpse_r2/stag_corpse_r2.blend','a1e97d07f3a2cadad06f97a4649f2f7d3ff3dd777349262d64f29b2a28b0df28')]:
 assert hashlib.sha256((ROOT/src).read_bytes()).hexdigest()==sha
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/src),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;t=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT']
 original=bpy.data.actions['QT_TRANSFER_Idle'];ground=bpy.data.actions['GROUND_Idle'];source=[]
 for f in range(1,102):
  action(t,original);action(root,ground);sc.frame_set(f);bpy.context.view_layer.update()
  source.append(({p.name:p.matrix.copy() for p in t.pose.bones},root.location.copy()))
 action(t,None);action(root,None);root.location=(0,0,0);bpy.context.view_layer.update()
 base=source[0][0];T={b.name:b.matrix_local.copy() for b in t.data.bones}
 limbs=[];goalrot={};worldrot=t.matrix_world.to_quaternion()
 def aim(name,v):
  current=worldrot@base[name].to_quaternion();direction=current@Vector((0,1,0));goalrot[name]=worldrot.inverted()@direction.rotation_difference(Vector(v).normalized())@current
 for side,sign in [('L',1),('R',-1)]:
  for fore in (True,False):
   prefix='Leg'+('F' if fore else 'B')+side
   vectors=[(.04*sign,.225,-.157),(.025*sign,-.36,-.06),(.015*sign,.27,.025)] if fore else [(.13*sign,-.32,-.15),(.025*sign,.35,-.09),(-.025*sign,-.35,-.03)]
   for k,v in enumerate(vectors,1):aim(prefix+str(k),v)
   aim(prefix+'Ankle',(0,.085,-.045))
   empty=bpy.data.objects.new('REST_HOOF_'+prefix,None);sc.collection.objects.link(empty)
   con=t.pose.bones[prefix+'3'].constraints.new('IK');con.target=empty;con.chain_count=3;con.use_tail=True;con.use_stretch=False;con.iterations=192;con.influence=0
   limbs.append((prefix,fore,empty,con))
 for name,angle in [('Neck1',65),('Neck2',70),('Neck3',60),('Head',-10)]:
  aim(name,(0,-math.cos(math.radians(angle)),math.sin(math.radians(angle))))
 def seeded(base,weight,front,back,pitch,ankle=None):
  desired={};pitchq=Quaternion((1,0,0),pitch)
  for p in t.pose.bones:
   local=base[p.parent.name].inverted()@base[p.name] if p.parent else base[p.name].copy()
   m=desired[p.parent.name]@local if p.parent else local
   if p.name=='Pelvis':m=Matrix.LocRotScale(m.translation,pitchq@m.to_quaternion(),Vector((1,1,1)))
   if p.name in goalrot:
    u=front if p.name.startswith('LegF') else back if p.name.startswith('LegB') else weight
    if p.name.endswith("Ankle") and ankle is not None:u=ankle
    q=m.to_quaternion().slerp(goalrot[p.name],u)
    m=Matrix.LocRotScale(m.translation,q,Vector((1,1,1)))
   desired[p.name]=m
  basis(t,desired);bpy.context.view_layer.update();return desired
 # End targets are measured from the complete folded seed, not guessed hoof points.
 root.location=source[0][1]+Vector((0,0,-.67));seeded(base,1,1,1,0)
 final={prefix:t.matrix_world@t.pose.bones[prefix+'3'].tail for prefix,_,_,_ in limbs}
 initial={prefix:(Matrix.Translation(source[0][1])@t.matrix_world)@base[prefix+'3'].translation for prefix,_,_,_ in []}
 root.location=source[0][1];basis(t,base);bpy.context.view_layer.update()
 initial={prefix:t.matrix_world@t.pose.bones[prefix+'3'].tail for prefix,_,_,_ in limbs}
 plans=[]
 for clip,n in [('LieDown',101),('LyingIdle',101),('Rise',101)]:
  rows=[];errors=[]
  for f in range(1,n+1):
   phase=(f-1)/100 if clip=='LieDown' else (101-f)/100 if clip=='Rise' else 1
   phase=max(0,min(1,phase));w=smooth(phase);front=smooth(phase/.78);back=smooth((phase-.16)/.84)
   index=(f-1)%100 if clip=='LyingIdle' else 0
   b,z=source[index];root.location=z+Vector((0,0,-.67*w));pitch=math.radians(9)*math.sin(math.pi*w)
   ankle=smooth((phase-.5)/.5)
   seeded(b,w,front,back,pitch,ankle)
   for prefix,fore,empty,con in limbs:
    u=front if fore else back;empty.location=initial[prefix].lerp(final[prefix],u);empty.location.z=initial[prefix].z+(final[prefix].z-initial[prefix].z)*ankle+.06*math.sin(math.pi*ankle)**2;con.influence=1
   bpy.context.view_layer.update()
   errors.append(max((t.matrix_world@t.pose.bones[prefix+'3'].tail-empty.location).length for prefix,_,empty,_ in limbs))
   rows.append((f,{p.name:p.matrix.copy() for p in t.pose.bones},root.location.copy()))
   for *_,con in limbs:con.influence=0
  plans.append((clip,rows,errors))
 for prefix,fore,empty,con in limbs:t.pose.bones[prefix+'3'].constraints.remove(con);bpy.data.objects.remove(empty,do_unlink=True)
 out=ROOT/('work/'+animal+'_rest_r3');out.mkdir(parents=True,exist_ok=True)
 stats=[]
 for clip,rows,errors in plans:
  a=bpy.data.actions.new('NATIVE_'+clip);a.use_fake_user=True;g=bpy.data.actions.new('GROUND_'+clip);g.use_fake_user=True;action(t,a);action(root,g);previous={}
  for f,m,z in rows:
   basis(t,m);root.location=z
   for p in t.pose.bones:
    p.rotation_mode='QUATERNION';q=p.rotation_quaternion.copy()
    if p.name in previous and q.dot(previous[p.name])<0:q.negate();p.rotation_quaternion=q
    previous[p.name]=q
    for c in ('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
   root.keyframe_insert('location',frame=f)
  linear(a);linear(g)
  stats.append({'clip':clip,'frames':len(rows),'max_hoof_ik_error_m':max(errors),'range':list(a.frame_range)})
 action(t,bpy.data.actions['NATIVE_LyingIdle']);action(root,bpy.data.actions['GROUND_LyingIdle']);sc.frame_start=1;sc.frame_end=101;sc.render.fps=30;sc.frame_set(1);bpy.context.view_layer.update()
 path=out/(animal+'_rest_r3.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
 records.append({'animal':animal,'source':src,'source_sha256':sha,'scene':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actions':stats,'final_hoof_targets':{k:list(v) for k,v in final.items()}})
 print('DEER_REST',animal,stats,flush=True)
(ROOT/'work/deer_rest_r3/build_r3.json').write_text(json.dumps({'status':'PROPOSED prototype; saved geometry/visual checks required; no export/install','provenance':gate,'animals':records},indent=2)+'\n',encoding='utf-8')
