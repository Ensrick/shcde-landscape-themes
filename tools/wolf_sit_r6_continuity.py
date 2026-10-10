"""Actual reopened full-skin and bone-motion step diagnostics; no pose authoring."""
from pathlib import Path
import bpy,json,sys,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
base=ROOT/'work/wolf_sit_r6';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}});prep=json.loads((base/'prepare.json').read_text(encoding='utf-8'));src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects['RealisticWolf_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticWolf_MESH']
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def points():
 ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
rows=[];ends={}
for clip in ('SitDown','SittingIdle','SitRise'):
 action(rig,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);first,last=map(round,rig.animation_data.action.frame_range);previous=None;oldq=None;worst={'vertex_step_m':0,'bone_angle_step_degrees':0}
 for j in range((last-first)*4+1):
  f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();xyz=points();q={p.name:p.matrix.to_quaternion().normalized() for p in rig.pose.bones}
  if previous is not None:
   step=float(np.linalg.norm(xyz-previous,axis=1).max());angles={n:math.degrees(2*math.acos(min(1,abs(v.dot(oldq[n]))))) for n,v in q.items()};bone=max(angles,key=angles.get);angle=angles[bone]
   if step>worst['vertex_step_m']:worst.update(vertex_step_m=step,vertex_step_frame=f)
   if angle>worst['bone_angle_step_degrees']:worst.update(bone_angle_step_degrees=angle,bone=bone,bone_step_frame=f)
  if j==0:ends[(clip,'start')]=xyz
  if j==(last-first)*4:ends[(clip,'end')]=xyz
  previous=xyz;oldq=q
 rows.append({'clip':clip,'quarter_frame_samples':(last-first)*4+1,**worst})
loops={f'{a}/{b}':float(np.linalg.norm(ends[a]-ends[b],axis=1).max()) for a,b in [(('SittingIdle','start'),('SittingIdle','end')),(('SitRise','end'),('SitDown','start'))]}
ok=all(r['vertex_step_m']<.03 and r['bone_angle_step_degrees']<5 for r in rows) and max(loops.values())<.00001
report={'status':'PASS_SAMPLED_SLOW_MOTION_CONTINUITY' if ok else 'FAILED_CONTINUITY_DIAGNOSTIC','scene_sha256':sha(src),'provenance':gate,'clips':rows,'loop_vertex_max_m':loops,'limits':{'maximum_skin_step_per_quarter_frame_m':.03,'maximum_bone_step_per_quarter_frame_degrees':5,'loop_vertex_difference_m':.00001},'limitations':'Slow rest-action discontinuity ceilings, not clinical joint limits, collision proof or anatomical approval.'};(base/'continuity.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)
assert ok,('inspect saved full-motion discontinuity diagnostic before sharing')
