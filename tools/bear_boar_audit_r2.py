"""Reopen native review scenes and verify original geometry/actions/contact. No writes to scenes."""
from pathlib import Path
import sys,json,hashlib,ast
import bpy
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[Path(__file__),ROOT/'tools/bear_boar_prepare_r1.py']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
tree=ast.parse(inputs[1].read_text());functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('geometry','tracks','action')]
exec(compile(ast.Module(body=functions,type_ignores=[]),str(inputs[1]),'exec'))
prep=json.loads((ROOT/'work/bear_boar_r1/prepare_r1.json').read_text());reports=[]
for record in prep['animals']:
 path=ROOT/record['scene'];assert hashlib.sha256(path.read_bytes()).hexdigest()==record['scene_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 assert geometry()==record['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in record['original_actions'].items())
 rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');root=bpy.data.objects['CONTACT_ROOT'];meshes=[o for o in bpy.data.objects if o.type=='MESH'];rows=[]
 for c in record['clips']:
  action(rig,bpy.data.actions['NATIVE_'+c['clip']]);action(root,bpy.data.actions['GROUND_'+c['clip']]);mins=[];lifts=[]
  for j in range((c['last']-c['first'])*4+1):
   f=c['first']+j*.25;bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   floor=1e6
   for o in meshes:
    ev=o.evaluated_get(dg);floor=min(floor,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
   mins.append(floor);lifts.append(root.location.z)
  assert min(mins)>=.0018,(record['animal'],c['clip'],min(mins))
  assert max(mins)<.012,(record['animal'],c['clip'],'floating',max(mins))
  rows.append({'clip':c['clip'],'quarter_samples':len(mins),'corrected_floor_min':min(mins),'corrected_floor_max':max(mins),'root_lift_min':min(lifts),'root_lift_max':max(lifts),'max_root_step_quarter_frame':max(abs(a-b) for a,b in zip(lifts,lifts[1:])),'source_contact_bound_status':c['floor_contact_status']})
 reports.append({'animal':record['animal'],'protected_geometry':'PASS','original_actions':'PASS','count_original_actions':len(record['original_actions']),'corrected_visible_floor':'PASS','source_contact_bound':'FAILED retained; original FBX surface below nominal Z0 exceeds12cm; not waived, no game approval','clips':rows,'joins':record['joins_max_vertex_error_m']})
 print('REOPEN_NATIVE_REST',record['animal'],len(record['original_actions']),rows,flush=True)
(ROOT/'work/bear_boar_r1/saved_scene_audit_r2.json').write_bytes((json.dumps({'provenance':gate,'status':'PROPOSED author review; source-origin/contact bound unresolved','animals':reports},indent=2)+'\n').encode())
