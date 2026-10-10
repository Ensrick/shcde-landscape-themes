"""Correct R6 loop closure and retime its full get-up; original actions untouched."""
from pathlib import Path
import bpy,json,sys,hashlib,math,ast
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
base=ROOT/'work/wolf_sit_r6';rec=json.loads((base/'prepare.json').read_text(encoding='utf-8'));src=ROOT/rec['scene'];assert sha(src)==rec['scene_sha256']
helper=ROOT/'tools/animal_death_effects_r1_prepare.py';tree=ast.parse(helper.read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),str(helper),'exec'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;t=bpy.data.objects['RealisticWolf_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];mesh=bpy.data.objects['RealisticWolf_MESH']
assert geometry(rec['original_objects'])==rec['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in rec['original_actions'].items())
def sample(name,f):
 action(t,bpy.data.actions['NATIVE_'+name]);action(root,bpy.data.actions['GROUND_'+name]);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();return {p.name:p.matrix_basis.copy() for p in t.pose.bones}
def mix(a,b,u):
 out={}
 for n in a:
  l,q,_=a[n].decompose();ll,qq,_=b[n].decompose();out[n]=Matrix.LocRotScale(l.lerp(ll,u),q.slerp(qq,u),Vector((1,1,1)))
 return out
rows={};counts={a['clip']:a['frames'] for a in rec['actions']}
for name in ('SitDown','SittingIdle','SitRise'):
 count=205 if name=='SitRise' else counts[name];rows[name]=[sample(name,1+(counts[name]-1)*i/(count-1)) for i in range(count)]
first=rows['SittingIdle'][0];last=rows['SittingIdle'][-1]
# Replace the donor's non-identical endpoint with a full-pose smooth closure.
for i in range(24):
 j=len(rows['SittingIdle'])-24+i;u=i/23;u=u*u*(3-2*u);rows['SittingIdle'][j]=mix(rows['SittingIdle'][j],first,u)
rows['SittingIdle'][-1]={n:m.copy() for n,m in first.items()}
# Preserve the full get-up; smooth its tiny initial pose difference into the new loop end.
for i in range(16):
 u=i/15;u=u*u*(3-2*u);rows['SitRise'][i]=mix(first,rows['SitRise'][i],u)
reports=[]
for name,frames in rows.items():
 action(t,None);action(root,None)
 for prefix in ('NATIVE_','GROUND_'):bpy.data.actions.remove(bpy.data.actions[prefix+name])
 a=bpy.data.actions.new('NATIVE_'+name);g=bpy.data.actions.new('GROUND_'+name);a.use_fake_user=g.use_fake_user=True;action(t,a);action(root,g);previous={};checks=[]
 for f,m in enumerate(frames,1):
  for p in t.pose.bones:p.matrix_basis=m[p.name];p.scale=(1,1,1);p.rotation_mode='QUATERNION';p.rotation_quaternion.normalize()
  root.location=(0,0,0);bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());root.location.z=.001-min((ev.matrix_world@v.co).z for v in ev.data.vertices)
  for p in t.pose.bones:
   q=p.rotation_quaternion
   if p.name in previous and q.dot(previous[p.name])<0:q.negate()
   previous[p.name]=q.copy()
   for ch in ('location','rotation_quaternion','scale'):p.keyframe_insert(ch,frame=f,group=p.name)
  root.keyframe_insert('location',frame=f);checks.append({'frame':f,'source_candidate':'R6','retimed_source_frame':1+(counts[name]-1)*(f-1)/(len(frames)-1),'root_floor_adjustment':root.location.z})
 for act in (a,g):
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      for key in curve.keyframe_points:key.interpolation='LINEAR'
 reports.append({'clip':name,'source_clip':next(a['source_clip'] for a in rec['actions'] if a['clip']==name),'frames':len(frames),'checks':checks})
assert geometry(rec['original_objects'])==rec['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in rec['original_actions'].items())
out=ROOT/'work/wolf_sit_r7';out.mkdir(exist_ok=True);path=out/'wolf_sit_r7.blend';action(t,bpy.data.actions['NATIVE_SittingIdle']);action(root,bpy.data.actions['GROUND_SittingIdle']);sc.frame_set(1);sc.frame_start=1;sc.frame_end=152;sc.render.fps=30;bpy.ops.wm.save_as_mainfile(filepath=str(path))
rec.update(status='PROPOSED R7; corrected continuity, author full-motion approval pending',scene=path.relative_to(ROOT).as_posix(),scene_sha256=sha(path),actions=reports,predecessor={'scene':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'continuity_sha256':sha(base/'continuity.json')},continuity_correction={'idle':'last24 frames smooth whole-pose closure to first pose','rise':'complete177-frame source retimed to205 frames; first16 frames smooth into exact seated endpoint'},provenance=gate)
(out/'prepare.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8');print('PREPARED',str(path),flush=True)
