"""Pose-aware fall smoothing on local quaternion tracks, protected endpoints.

Standing IK is deliberately not applied to folded/fallen limbs. Full source
body/fall timing and rigid chest arrow/blood are retained. Offline candidate.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
from mathutils import Quaternion
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['deer','stag'],required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);animal=args.animal
base=ROOT/'work/deer_leg_timing_r2'/animal/'candidate_v2';src=base/(animal+'_foreleg_stable_r2.blend');out=base/(animal+'_all_clips_r2.blend');assert not out.exists()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
t=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticDeer_BODY'];sc=bpy.context.scene
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def curves(a):return [f for l in a.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
def sig(a):return hashlib.sha256(json.dumps([(f.data_path,f.array_index,[(list(k.co),k.interpolation,list(k.handle_left),list(k.handle_right)) for k in f.keyframe_points]) for f in curves(a)],separators=(',',':')).encode()).hexdigest()
original={a.name:sig(a) for a in bpy.data.actions}
names=[f'LegF{s}{v}' for s in ('L','R') for v in ('1','2','3','Ankle')]
a=bpy.data.actions['QT_TRANSFER_Death'];g=bpy.data.actions['GROUND_Death'];first,last=map(float,a.frame_range)
assign(t,a);assign(root,g);samples=[]
for j in range(round((last-first)*4)+1):
 f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 row={n:t.pose.bones[n].rotation_quaternion.copy() for n in names}
 if samples:
  for n,q in row.items():
   if q.dot(samples[-1][n])<0:q.negate()
 samples.append(row)
candidate=a.copy();candidate.name='FORELEG_STABLE_Death';candidate.use_fake_user=True
for layer in candidate.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for f in list(bag.fcurves):
    if any(f.data_path==f'pose.bones["{n}"].rotation_quaternion' for n in names):bag.fcurves.remove(f)
assign(t,candidate)
for i,row in enumerate(samples):
 frame=first+i*.25
 for n in names:
  center=row[n];acc=[0.,0.,0.,0.];weight=0
  # Smooth short-lived branch/rotation impulses without time-warping the fall.
  for k in range(max(0,i-12),min(len(samples),i+13)):
   w=math.exp(-.5*((k-i)/4.0)**2);q=samples[k][n].copy()
   if q.dot(center)<0:q.negate()
   for c in range(4):acc[c]+=w*q[c]
   weight+=w
  filtered=Quaternion([v/weight for v in acc]);filtered.normalize()
  edge=min((frame-first)/2,(last-frame)/2,1.0);edge=edge*edge*(3-2*edge)
  q=center.slerp(filtered,edge);bone=t.pose.bones[n];bone.rotation_quaternion=q;bone.keyframe_insert('rotation_quaternion',frame=frame,group=n)
for f in curves(candidate):
 if any(f.data_path==f'pose.bones["{n}"].rotation_quaternion' for n in names):
  for k in f.keyframe_points:k.interpolation='LINEAR'
ground=g.copy();ground.name='FORELEG_GROUND_Death';ground.use_fake_user=True
assign(root,g);values=[]
for i in range(len(samples)):
 f=first+i*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());floor=min((ev.matrix_world@v.co).z for v in ev.data.vertices)
 delta=.001-floor;assert abs(delta)<.075,(animal,f,'large new contact correction',delta)
 values.append((f,root.location.copy(),delta))
assign(root,ground)
for f,loc,delta in values:
 root.location=loc;root.location.z+=delta;root.keyframe_insert('location',frame=f)
for f in curves(ground):
 for k in f.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[n])==h for n,h in original.items())
clips=[]
for name in ('Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating','Death','ArrowDeath','LieDown','LyingIdle','Rise'):
 rest=name in ('LieDown','LyingIdle','Rise');act=('NATIVE_' if rest else 'FORELEG_STABLE_')+('Death' if name=='ArrowDeath' else name)
 grd=('GROUND_' if rest else 'FORELEG_GROUND_')+('Death' if name=='ArrowDeath' else name)
 assert act in bpy.data.actions and grd in bpy.data.actions,(name,act,grd)
 clips.append({'clip':name,'action':act,'ground':grd,'range':list(bpy.data.actions[act].frame_range),'forelegs_modified':not rest,'rest_preserved':rest,'arrow':name=='ArrowDeath','blood':name in ('Death','ArrowDeath')})
assign(t,bpy.data.actions['FORELEG_STABLE_Idle']);assign(root,bpy.data.actions['FORELEG_GROUND_Idle']);sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out))
(base/'all_clips.json').write_bytes((json.dumps({'animal':animal,'scene':out.relative_to(ROOT).as_posix(),'scene_sha256':sha(out),'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'provenance':gate,'clips':clips,'preserved_actions':original,'death_filter_sigma_frames':1,'death_filter_radius_frames':3,'preserved_endpoint_frames':True,'max_new_death_contact_correction_m':max(abs(v[2]) for v in values)},indent=2)+'\n').encode())
print('CERVID_ALL_CLIPS',animal,len(clips),flush=True)
