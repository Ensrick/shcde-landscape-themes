"""Measure supplied bear locomotion without modifying the saved source."""
from pathlib import Path
import sys,json,hashlib
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
out=ROOT/'work/bear_inplace_r1';out.mkdir(exist_ok=True)
dest=out/'baseline.json';assert not dest.exists()
meta=next(v for v in json.loads((ROOT/'work/animal_death_effects_r1/prepare.json').read_bytes())['animals'] if v['animal']=='bear')
src=ROOT/meta['scene'];assert sha(src)==meta['scene_sha256']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=bpy.data.objects[meta['rig']];root=bpy.data.objects['CONTACT_ROOT']
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a.slots:o.animation_data.action_slot=a.slots[0]
records=[]
for label in ('Walk','Run'):
 a=bpy.data.actions['REVIEW_'+label];g=bpy.data.actions['REVIEW_GROUND_'+label];action(rig,a);action(root,g)
 first,last=map(round,a.frame_range);rows=[]
 for j in range((last-first)*4+1):
  f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  bones={b.name:list(rig.matrix_world@b.head) for b in rig.pose.bones}
  rows.append({'frame':f,'rig_origin':list(rig.matrix_world.translation),'contact_origin':list(root.location),'bones':bones})
 moves=[]
 for n in rig.pose.bones.keys():
  xyz=np.array([v['bones'][n] for v in rows]);moves.append({'bone':n,'parent':rig.data.bones[n].parent.name if rig.data.bones[n].parent else None,'start':xyz[0].tolist(),'end':xyz[-1].tolist(),'delta':(xyz[-1]-xyz[0]).tolist(),'span':np.ptp(xyz,axis=0).tolist()})
 tracks=[{'path':f.data_path,'index':f.array_index,'first':list(f.keyframe_points[0].co),'last':list(f.keyframe_points[-1].co)} for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves if f.keyframe_points and ('.location' in f.data_path or f.data_path=='location')]
 records.append({'clip':label,'action':a.name,'ground':g.name,'range':[first,last],'bones':moves,'location_tracks':tracks,'samples':rows})
 print('BEAR_MOTION',label,json.dumps([v for v in moves if v['parent'] is None or max(v['span'][:2])>.4]),flush=True)
dest.write_bytes((json.dumps({'source':meta['scene'],'source_sha256':sha(src),'provenance':gate,'rig':rig.name,'rig_scale':list(rig.scale),'objects':[(o.name,o.type,o.parent.name if o.parent else None) for o in bpy.data.objects],'clips':records},indent=2)+'\n').encode())
