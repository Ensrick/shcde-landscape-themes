"""Read-only saved source diagnostic: donor/transfer leg trajectories and quaternion signs."""
from pathlib import Path
import sys, json, hashlib, math
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
OUT=ROOT/'work/deer_leg_timing_r1';OUT.mkdir(exist_ok=True,parents=True)
assert not (OUT/'inspection.json').exists()
def curves(a):
 return [f for l in a.layers for s in l.strips for bag in s.channelbags for f in bag.fcurves]
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
reports=[]
for animal,path in [('deer','work/deer_demo_fit_r1/deer_fit_r1.blend'),('stag','work/stag_corpse_r2/stag_corpse_r2.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/path),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;t=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];donor=bpy.data.objects['QuaterniusDeer_SOURCE'];donor.hide_set(False)
 report={'animal':animal,'scene':path,'sha256':sha(ROOT/path),'actions':[],'rigs':[{o.name:len(o.pose.bones)} for o in (t,donor)],'target_bones':[b.name for b in t.pose.bones if 'LegF' in b.name]}
 for clip in ['Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating','Death']:
  a=bpy.data.actions['QT_TRANSFER_'+clip];assign(t,a);assign(root,bpy.data.actions['GROUND_'+clip]);src=bpy.data.actions['AnimalArmature|'+clip];assign(donor,src)
  first,last=map(float,a.frame_range);fps=30;groups={}
  for f in curves(a):
   if f.data_path.endswith('rotation_quaternion'):groups.setdefault(f.data_path,{})[f.array_index]=f
  flips=[]
  for name,g in groups.items():
   if set(g)!={0,1,2,3}:continue
   old=None
   for frame in range(math.ceil(first),math.floor(last)+1):
    q=[g[i].evaluate(frame) for i in range(4)]
    if old and sum(x*y for x,y in zip(old,q))<0:flips.append({'bone':name,'frame':frame,'dot':sum(x*y for x,y in zip(old,q))})
    old=q
  samples=[]
  for j in range(round((last-first)*4)+1):
   f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   samples.append({'frame':f,'target':{side:list(t.matrix_world@t.pose.bones['LegF'+side+'Ankle'].head) for side in ('L','R')},'donor':{side:list(donor.matrix_world@donor.pose.bones['IKFrontLeg.'+side].head) for side in ('L','R')},'root_z':root.location.z})
  stats={}
  for kind in ('target','donor'):
   for side in ('L','R'):
    pairs=[]
    for old,new in zip(samples,samples[1:]):
     v=[(new[kind][side][i]-old[kind][side][i])*fps*4 for i in range(3)]
     pairs.append({'frame':new['frame'],'z_speed':v[2],'speed':math.sqrt(sum(x*x for x in v)),'z':new[kind][side][2]})
    stats[kind+'_'+side]={'worst_down':sorted(pairs,key=lambda r:r['z_speed'])[:8],'worst_speed':sorted(pairs,key=lambda r:r['speed'],reverse=True)[:8],'height_range':[min(s[kind][side][2] for s in samples),max(s[kind][side][2] for s in samples)]}
  report['actions'].append({'clip':clip,'range':[first,last],'quaternion_sign_flips':flips,'stats':stats,'samples':samples})
  print('LEG_DIAGNOSTIC',animal,clip,'sign_flips',len(flips),'target_worst_down',min(v['worst_down'][0]['z_speed'] for k,v in stats.items() if k.startswith('target')),flush=True)
 reports.append(report)
(OUT/'inspection.json').write_bytes((json.dumps({'provenance':gate,'reports':reports},indent=2)+'\n').encode())
