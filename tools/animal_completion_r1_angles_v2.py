"""Correct quaternion-sign diagnostic ambiguity without altering motion/gates.

Reuses hash-bound saved skin audit, then re-evaluates every quarter-frame angle.
"""
from pathlib import Path
import bpy,json,sys,hashlib,math,ast
from mathutils import Quaternion
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__)),'tools/animal_death_effects_r1_prepare.py':sha(ROOT/'tools/animal_death_effects_r1_prepare.py')}})
tree=ast.parse((ROOT/'tools/animal_death_effects_r1_prepare.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='action'],type_ignores=[]),'frozen-action-assignment','exec'))
angle=lambda a,b:2*math.acos(min(1,max(0,abs(a.normalized().dot(b.normalized())))))
assert angle(Quaternion((1,0,0,0)),Quaternion((-1,0,0,0)))==0
assert abs(angle(Quaternion((1,0,0,0)),Quaternion((0,1,0,0)))-math.pi)<1e-8
raw=ROOT/'work/animal_completion_r1/saved_audit.json';audit=json.loads(raw.read_text(encoding='utf-8'));rows=[]
for item in audit['candidates']:
 rec=json.loads((ROOT/'work/animal_completion_r1'/item['animal']/'prepare.json').read_text(encoding='utf-8'));assert rec['scene_sha256']==item['scene_sha256']==sha(ROOT/rec['scene']);bpy.ops.wm.open_mainfile(filepath=str(ROOT/rec['scene']),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[rec['rig']];root=bpy.data.objects['CONTACT_ROOT'];clips=[]
 for c in rec['clips']:
  action(rig,bpy.data.actions[c['review_action']]);action(root,bpy.data.actions[c['ground_action']]);previous=None;maximum=0;count=0;first=None;last=None
  for i in range((c['last']-c['first'])*4+1):
   f=c['first']+i/4;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();q={b.name:b.matrix.to_quaternion() for b in rig.pose.bones}
   if previous:maximum=max(maximum,max(angle(previous[n],v) for n,v in q.items()))
   if first is None:first=q
   last=q;previous=q;count+=1
  clips.append({'clip':c['clip'],'samples':count,'max_quarter_bone_angle_degrees':math.degrees(maximum),'first_last_bone_angle_degrees_diagnostic':math.degrees(max(angle(first[n],last[n]) for n in first))});print('CANONICAL_ANGLE',item['animal'],clips[-1],flush=True)
 rows.append({'animal':item['animal'],'scene_sha256':item['scene_sha256'],'clips':clips})
(ROOT/'work/animal_completion_r1/canonical_angles_v2.json').write_text(json.dumps({'date':'2026-10-10','provenance':gate,'bound_saved_skin_audit_sha256':sha(raw),'q_sign_regression':'PASS q and -q same rotation, opposite180deg remains180deg','candidates':rows,'status':'CORRECTED_DIAGNOSTIC_ONLY; no motion, geometry, source or acceptance-gate changes'},indent=2)+'\n',encoding='utf-8',newline='\n')
