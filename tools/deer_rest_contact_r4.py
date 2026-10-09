"""R3 has up to38mm transition toe penetration. Correct root contact only.

The full body action is preserved exactly. Fail before saving if the required
correction exceeds50mm; retain diagnostics rather than lifting an invalid pose.
"""
from pathlib import Path
import bpy,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
records=[]
for animal in ['deer','stag']:
 src=ROOT/('work/'+animal+'_rest_r3/'+animal+'_rest_r3.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;t=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT']
 surfaces=[bpy.data.objects['RealisticDeer_BODY']]+[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Deer_Antler')]
 stats=[]
 for clip in ['LieDown','LyingIdle','Rise']:
  a=bpy.data.actions['NATIVE_'+clip];g=bpy.data.actions['GROUND_'+clip];action(t,a);action(root,g);rows=[]
  for j in range(int((a.frame_range[1]-1)*4)+1):
   f=1+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();floor=1e6
   for o in surfaces:
    ev=o.evaluated_get(dg);floor=min(floor,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
   lift=max(0,.002-floor);rows.append((f,root.location.copy(),lift,floor))
  assert max(r[2] for r in rows)<.05,(animal,clip,'Excessive lift')
  g.name='BEFORE_R4_GROUND_'+clip;out=g.copy();out.name='GROUND_'+clip;out.use_fake_user=True;action(root,out)
  for f,z,lift,_ in rows:
   root.location=z;root.location.z+=lift;root.keyframe_insert('location',frame=f)
  for l in out.layers:
   for s in l.strips:
    for bag in s.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
  stats.append({'clip':clip,'samples':len(rows),'original_min_visible_z':min(r[3] for r in rows),'max_contact_correction_m':max(r[2] for r in rows)})
 outdir=ROOT/('work/'+animal+'_rest_r4');outdir.mkdir(parents=True,exist_ok=True)
 action(t,bpy.data.actions['NATIVE_LyingIdle']);action(root,bpy.data.actions['GROUND_LyingIdle']);sc.frame_set(1)
 dest=outdir/(animal+'_rest_r4.blend');bpy.ops.wm.save_as_mainfile(filepath=str(dest))
 records.append({'animal':animal,'source':src.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scene':dest.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'actions':stats})
 print('CERVID_CONTACT',animal,stats,flush=True)
out=ROOT/'work/deer_rest_r4';out.mkdir(parents=True,exist_ok=True)
(out/'contact_r4.json').write_text(json.dumps({'status':'PROPOSED contact-only correction; reopen/audit/review required','provenance':gate,'animals':records},indent=2)+'\n',encoding='utf-8')
