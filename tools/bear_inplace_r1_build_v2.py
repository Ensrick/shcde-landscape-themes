"""Remove only linear horizontal object travel; independently audit saved result."""
from pathlib import Path
import sys,json,hashlib,ast,argparse
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in (Path(__file__),ROOT/'tools/bear_boar_prepare_r1.py')}})
tree=ast.parse((ROOT/'tools/bear_boar_prepare_r1.py').read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('geometry','tracks','action')],type_ignores=[]),'protected-signatures','exec'))
p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
base=ROOT/'work/bear_inplace_r1';out=base/'candidate_v2';out.mkdir(exist_ok=True);src=ROOT/'work/animal_death_effects_r1/bear_death_effects_r1.blend';saved=out/'bear_inplace_r1.blend'
baseline=json.loads((base/'baseline.json').read_bytes());assert sha(src)==baseline['source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=bpy.data.objects['RigRoot'];contact=bpy.data.objects['CONTACT_ROOT'];mesh=bpy.data.objects['sm_3_0_0']
protected=geometry();original={a.name:tracks(a) for a in bpy.data.actions}
def points():
 ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3);ev.data.vertices.foreach_get('co',v);m=np.array(ev.matrix_world);return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
refs={};rows=[]
for c in baseline['clips']:
 first,last=c['range'];action(rig,bpy.data.actions[c['action']]);action(contact,bpy.data.actions[c['ground']]);samples=[]
 for s in c['samples']:
  f=s['frame'];sc.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();samples.append({'frame':f,'origin':np.array(rig.matrix_world.translation),'mesh':points(),'bone_matrices':{b.name:np.array(rig.matrix_world@b.matrix) for b in rig.pose.bones}})
 delta=samples[-1]['origin']-samples[0]['origin'];delta[2]=0
 refs[c['clip']]={'samples':samples,'delta':delta,'first':first,'last':last,'ground':c['ground']}
 assert np.linalg.norm(delta)>.01,'Baseline must expose horizontal locomotion drift'
 if not args.audit:
  a=bpy.data.actions[c['action']].copy();a.name='INPLACE_'+c['clip'];a.use_fake_user=True
  # Object location is in the FBX parent space: local Z here maps to world -Y.
  # Never zero local Z blindly; that can flatten height on a different source.
  sc.frame_set(first);bpy.context.view_layer.update();assert rig.parent is not None;parent=rig.parent.matrix_world@rig.matrix_parent_inverse;local=parent.to_3x3().inverted()@Vector(delta)
  fcs=[f for l in a.layers for s in l.strips for bag in s.channelbags for f in bag.fcurves if f.data_path=='location']
  assert len(fcs)==3 and not rig.constraints and not a.layers[0].strips[0].channelbags[0].fcurves[0].modifiers
  for fc in fcs:
   assert not fc.modifiers
   for k in fc.keyframe_points:
    for attr in ('co','handle_left','handle_right'):
     v=getattr(k,attr);v.y-=local[fc.array_index]*(v.x-first)/(last-first)
  rows.append({'clip':c['clip'],'source_action':c['action'],'action':a.name,'ground':c['ground'],'range':[first,last],'removed_world_delta':delta.tolist(),'removed_local_delta':list(local),'source_stride_m':float(np.linalg.norm(delta)),'source_period_seconds':(last-first)/30,'source_speed_m_s':float(np.linalg.norm(delta))*30/(last-first)})
if args.audit:
 prep=json.loads((out/'prepare.json').read_bytes());assert sha(saved)==prep['scene_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(saved),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;rig=bpy.data.objects['RigRoot'];contact=bpy.data.objects['CONTACT_ROOT'];mesh=bpy.data.objects['sm_3_0_0'];rows=prep['clips']
else:
 assert geometry()==protected and all(tracks(bpy.data.actions[n])==h for n,h in original.items())
 action(rig,bpy.data.actions['INPLACE_Run']);action(contact,bpy.data.actions['REVIEW_GROUND_Run']);sc.frame_set(1)
 sc.frame_start=1;sc.frame_end=18;assert not saved.exists();bpy.ops.wm.save_as_mainfile(filepath=str(saved))
 (out/'prepare.json').write_bytes((json.dumps({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'scene':saved.relative_to(ROOT).as_posix(),'scene_sha256':sha(saved),'geometry_sha256':protected,'original_actions':original,'clips':rows,'provenance':gate,'status':'PROPOSED offline in-place locomotion; not sprites/installed'},indent=2)+'\n').encode())
assert geometry()==protected and all(tracks(bpy.data.actions[n])==h for n,h in original.items())
checks=[]
for c in rows:
 ref=refs[c['clip']];action(rig,bpy.data.actions[c['action']]);action(contact,bpy.data.actions[c['ground']]);maxmesh=0;maxbone=0;zs=[];origins=[];clouds=[]
 for s in ref['samples']:
  f=s['frame'];sc.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();shift=ref['delta']*(f-ref['first'])/(ref['last']-ref['first']);xyz=points();maxmesh=max(maxmesh,float(np.max(np.linalg.norm(xyz-(s['mesh']-shift),axis=1))));origins.append(np.array(rig.matrix_world.translation));zs.append(float(xyz[:,2].min()));clouds.append(xyz)
  for b in rig.pose.bones:
   expected=s['bone_matrices'][b.name].copy();expected[:3,3]-=shift;maxbone=max(maxbone,float(np.max(np.abs(np.array(rig.matrix_world@b.matrix)-expected))))
 drift=float(np.linalg.norm((origins[-1]-origins[0])[:2]));join=float(np.max(np.linalg.norm(clouds[-1]-clouds[0],axis=1)))
 assert maxmesh<.000015 and maxbone<.000015 and drift<.00001 and min(zs)>-.0041,(c['clip'],maxmesh,maxbone,drift,min(zs))
 checks.append({'clip':c['clip'],'quarter_samples':len(origins),'baseline_horizontal_travel_m':float(np.linalg.norm(ref['delta'])),'candidate_horizontal_travel_m':drift,'baseline_fixed_anchor_gate':'FAIL','candidate_fixed_anchor_gate':'PASS','maximum_world_mesh_error_vs_translated_source_m':maxmesh,'maximum_bone_matrix_error_vs_translated_source':maxbone,'minimum_floor_z_m':min(zs),'source_vertical_origin_span_m':float(np.ptp([s['origin'][2] for s in ref['samples']])),'candidate_vertical_origin_span_m':float(np.ptp(np.array(origins)[:,2])),'loop_mesh_join_max_m':join,'body_motion_timing_and_contact':'Preserved, not flattened or independently re-centred per pose'})
 print('BEAR_INPLACE_PASS',c['clip'],json.dumps(checks[-1]),flush=True)
dest=out/('saved_audit.json' if args.audit else 'build_audit.json');assert not dest.exists();dest.write_bytes((json.dumps({'scene_sha256':sha(saved),'original_actions_preserved':len(original),'geometry_skin_rest_unchanged':True,'checks':checks,'provenance':gate,'author_verdict':'PENDING','native_export_install_and_game_speed_match':'NOT TESTED'},indent=2)+'\n').encode())
