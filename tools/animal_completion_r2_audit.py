"""Reopen saved candidates; preserve source signatures and inspect actual skin.

Keep source root-bound failures separate from corrected-ground preview passes.
"""
from pathlib import Path
import bpy,sys,json,hashlib,ast
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__)), 'tools/animal_death_effects_r1_prepare.py':sha(ROOT/'tools/animal_death_effects_r1_prepare.py')}})
tree=ast.parse((ROOT/'tools/animal_death_effects_r1_prepare.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),'frozen-death-utilities','exec'))
results=[]
for animal in ('boarattack','fawn'):
 base=ROOT/('work/animal_completion_r2' if animal=='fawn' else 'work/animal_completion_r1')/animal;rec=json.loads((base/'prepare.json').read_text(encoding='utf-8'));assert sha(ROOT/rec['scene'])==rec['scene_sha256'];assert sha(ROOT/rec['source'])==rec['source_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/rec['scene']),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[rec['rig']];root=bpy.data.objects['CONTACT_ROOT'];parts=[bpy.data.objects[n] for n in rec['parts']]
 assert geometry(list(bpy.data.objects.keys()))==rec['protected_geometry'];assert all(tracks(bpy.data.actions[n])==h for n,h in rec['original_actions'].items())
 def points(o):
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
 rows=[]
 for clip in rec['clips']:
  action(rig,bpy.data.actions[clip['review_action']]);action(root,bpy.data.actions[clip['ground_action']]);f0,f1=clip['first'],clip['last'];previous=None;minfloor=1e9;maxstep=0;arrowdistance=0;maxboneangle=0;previousbones=None
  for i in range((f1-f0)*4+1):
   f=f0+i/4;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();cloud=np.concatenate([points(o) for o in parts]);z=float(cloud[:,2].min());assert z>=-.0041,(animal,clip['clip'],f,z);minfloor=min(minfloor,z);assert np.isfinite(cloud).all();assert not (animal=='fawn' and (clip['clip']=='LyingIdle' or clip['clip']=='Death' and f==f1)) or z<=.025,('REST_CORPSE_FLOAT',animal,clip['clip'],f,z)
   if previous is not None:maxstep=max(maxstep,float(np.linalg.norm(cloud-previous,axis=1).max()))
   rotations={b.name:b.matrix.to_quaternion() for b in rig.pose.bones}
   if previousbones:maxboneangle=max(maxboneangle,max(2*__import__('math').acos(min(1,abs(previousbones[n].normalized().dot(q.normalized())))) for n,q in rotations.items()))
   previousbones=rotations;previous=cloud
   if animal=='fawn' and clip['clip']=='Death':
    arrow=points(bpy.data.objects['DEFX_Arrow']);assert float(arrow[:,2].min())>=-.0041;body=parts[0];ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());tree=BVHTree.FromPolygons([Vector(v) for v in points(body)],[list(p.vertices) for p in ev.data.polygons]);hit=tree.find_nearest(Vector(arrow[:8].mean(axis=0)));arrowdistance=max(arrowdistance,hit[3]);assert hit[3]<.045,(animal,f,'arrow detaches',hit[3])
  rows.append({'clip':clip['clip'],'quarter_samples':(f1-f0)*4+1,'min_world_skin_z':minfloor,'max_quarter_skin_step_m_diagnostic':maxstep,'max_quarter_bone_angle_rad_diagnostic':maxboneangle,'max_arrow_entry_gap_m':arrowdistance,'original_source_root_bound_status':clip['source_root_bound_status'],'corrected_ground_preview':'PASS','anatomy_and_native_playback':'AUTHOR_REVIEW_PENDING'})
  print('SAVED_AUDIT',animal,clip['clip'],rows[-1],flush=True)
 results.append({'animal':animal,'scene_sha256':rec['scene_sha256'],'source_sha256':rec['source_sha256'],'original_action_count':len(rec['original_actions']),'geometry_uv_skin_weights_rest_bones_preserved':True,'original_action_curves_preserved':True,'clips':rows})
(ROOT/'work/animal_completion_r2/saved_audit.json').write_text(json.dumps({'date':'2026-10-10','provenance':gate,'candidates':results,'status':'PASS corrected-ground/source preservation; source root-bound FAIL retained; native/anatomy/author acceptance unresolved'},indent=2)+'\n',encoding='utf-8',newline='\n')
