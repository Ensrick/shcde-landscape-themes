"""Preserve approved whole rest pose and scale its actual ground controller.

R1 no-penetration check missed a floating rest. Retain failed R1; require contact.
"""
from pathlib import Path
import sys,json,hashlib,ast
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
recipe=ROOT/'tools/animal_death_effects_r1_prepare.py';gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in [Path(__file__),recipe]+[p for p in (ROOT/'assets_src/deer_demo_r1').rglob('*') if p.is_file()]}})
tree=ast.parse(recipe.read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),str(recipe),'exec'))
previous=json.loads((ROOT/'work/animal_completion_r1/fawn/prepare.json').read_text(encoding='utf-8'));src=ROOT/previous['scene'];assert sha(src)==previous['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[previous['rig']];root=bpy.data.objects['CONTACT_ROOT'];parts=[bpy.data.objects[n] for n in previous['parts']];original={a.name:tracks(a) for a in bpy.data.actions};protected=geometry(list(bpy.data.objects.keys()))
out=ROOT/'work/animal_completion_r2/fawn';assert not out.exists();out.mkdir(parents=True);rows=[]
for c in previous['clips']:
 action(rig,bpy.data.actions[c['review_action']]);source_ground=bpy.data.actions['GROUND_'+c['clip']];samples=[]
 for i in range((c['last']-c['first'])*4+1):
  f=c['first']+i/4;action(root,source_ground);sc.frame_set(int(f),subframe=f-int(f));root.location*=.58;root.scale=(.58,)*3;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();minimum=min((o.evaluated_get(dg).matrix_world@v.co).z for o in parts for v in o.evaluated_get(dg).data.vertices);samples.append((f,root.location.copy()+Vector((0,0,max(0,.002-minimum)))))
 g=bpy.data.actions.new('COMPLETE_R2_GROUND_'+c['clip']);g.use_fake_user=True;action(root,g)
 for f,loc in samples:root.location=loc;root.keyframe_insert('location',frame=f)
 for l in g.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
 minz=1e9;maxz=-1e9
 for f,_ in samples:
  sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z=min((o.evaluated_get(dg).matrix_world@v.co).z for o in parts for v in o.evaluated_get(dg).data.vertices);minz=min(minz,z);maxz=max(maxz,z);assert z>=-.0041
  if c['clip']=='LyingIdle' or c['clip']=='Death' and f==c['last']:assert z<=.025,('REST_CORPSE_FLOAT',c['clip'],f,z)
 maximum=max(abs(loc.z) for _,loc in samples);row={**c,'ground_action':g.name,'source_ground_action':source_ground.name,'scaled_approved_ground_controller':True,'min_skin_z':minz,'max_lowest_skin_z':maxz,'max_root_lift':maximum,'source_root_bound_status':'FAIL_RETAINED' if maximum>.12 else 'PASS','rest_corpse_contact_gate':'PASS' if c['clip'] in ('LyingIdle','Death') else 'NOT_CONSTANT_GROUND_CONTACT_REQUIRED'};rows.append(row);print('R2_GROUND',c['clip'],minz,maxz,maximum,flush=True)
death=next(c for c in rows if c['clip']=='Death');action(rig,bpy.data.actions[death['review_action']]);action(root,bpy.data.actions[death['ground_action']]);sc.frame_set(death['last']);bpy.context.view_layer.update();land=rig.matrix_world@rig.pose.bones['Chest'].head;land.z=.004;bpy.data.objects['DEFX_Blood'].location=land
assert geometry(list(bpy.data.objects.keys()))==protected;assert all(tracks(bpy.data.actions[n])==h for n,h in original.items());action(rig,bpy.data.actions[rows[0]['review_action']]);action(root,bpy.data.actions[rows[0]['ground_action']]);sc.frame_set(rows[0]['first']);path=out/'fawn_ground_r2.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
rec={**previous,'source':previous['scene'],'source_sha256':sha(src),'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':sha(path),'original_actions':original,'protected_geometry':protected,'clips':rows,'provenance':gate,'status':'PROPOSED_R2 actual approved ground action scaled; R1 failed float retained; native/export/live unresolved'};(out/'prepare.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8',newline='\n')
