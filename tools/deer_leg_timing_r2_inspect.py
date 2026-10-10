"""Read-only complete cervid foreleg continuity inventory; no source writes."""
from pathlib import Path
import bpy, sys, json, math, hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
out=ROOT/'work/deer_leg_timing_r2';out.mkdir(exist_ok=True)
dest=out/'inventory.json';assert not dest.exists()
records=[]
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
for animal in ('deer','stag'):
 for kind,path in [('full',f'work/animal_death_effects_r1/{animal}_death_effects_r1.blend'),('rest',f'work/{animal}_rest_r4/{animal}_rest_r4.blend')]:
  src=ROOT/path;bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
  t=bpy.data.objects['RealisticDeer_TARGET'];r=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene
  clips=('Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating','Death') if kind=='full' else ('LieDown','LyingIdle','Rise')
  for clip in clips:
   a=bpy.data.actions[('QT_TRANSFER_' if kind=='full' else 'NATIVE_')+clip];g=bpy.data.actions['GROUND_'+clip];assign(t,a);assign(r,g)
   first,last=map(float,a.frame_range);previous={};steps={};where={};poses=[]
   for j in range(round((last-first)*4)+1):
    f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
    for side in ('L','R'):
     for part in ('1','2','3','Ankle'):
      n=f'LegF{side}{part}';q=(t.matrix_world@t.pose.bones[n].matrix).to_quaternion()
      if n in previous:
       step=math.degrees(2*math.acos(min(1,abs(q.dot(previous[n])))))
       if step>steps.get(n,0):steps[n]=step;where[n]=f
      previous[n]=q.copy()
    poses.append({'frame':f,'ankles':{s:list(t.matrix_world@t.pose.bones[f'LegF{s}Ankle'].head) for s in ('L','R')}})
   speed={s:min((b['ankles'][s][2]-a['ankles'][s][2])*120 for a,b in zip(poses,poses[1:])) for s in ('L','R')}
   row={'animal':animal,'kind':kind,'clip':clip,'scene':path,'scene_sha256':sha(src),'action':a.name,'ground':g.name,'range':[first,last],'max_quarter_rotation_deg':steps,'worst_frames':where,'max_downward_ankle_speed':speed,'poses':poses}
   records.append(row);print('CERVID_INVENTORY',animal,clip,'degrees',round(max(steps.values()),3),'at',where,'down',speed,flush=True)
  print('SOURCE_OBJECTS',animal,kind,[(o.name,o.type) for o in bpy.data.objects if o.type=='ARMATURE'],flush=True)
dest.write_bytes((json.dumps({'provenance':gate,'clips':records},indent=2)+'\n').encode())
