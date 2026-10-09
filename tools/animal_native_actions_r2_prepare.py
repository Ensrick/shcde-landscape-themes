"""Copy original complete animal library actions into isolated review scenes.

No retarget, skin edit, limb key authoring or public boar release.
"""
from pathlib import Path
import bpy,sys,json,hashlib,ast,argparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['bear','boar'],required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
OUT=ROOT/'work/animal_native_actions_r2';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[Path(__file__),ROOT/'tools/bear_boar_prepare_r1.py']+list((ROOT/('assets_src/bear_wildmesh_r1' if args.animal=='bear' else 'assets_src/boar_personal_review_r1')).iterdir())
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
if args.animal=='boar':
 intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text());assert intake['permitted_intended_use'].startswith('Local personal') and intake['release_block']
tree=ast.parse(inputs[1].read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('geometry','tracks','action')],type_ignores=[]),str(inputs[1]),'exec'))
receipt=json.loads((ROOT/'art/animals/bear_boar_r1/REVIEW_RECEIPT.json').read_text());base=next(a for a in receipt['preparation']['animals'] if a['animal']==args.animal);src=ROOT/base['scene'];assert sha(src)==base['scene_sha256']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');meshes=[o for o in bpy.data.objects if o.type=='MESH'];root=bpy.data.objects['CONTACT_ROOT'];protected=geometry();original={a.name:tracks(a) for a in bpy.data.actions}
names=({'StandIdle':'Stand_Breathing_01','LookAround':'Stand_Idle_01','LookAround2':'Stand_Idle_02','Walk':'Walk','Run':'Run','Feeding':'Stand_Eating_01','AttackHigh':'Attack_StandAngry_01_High','AttackLow':'Attack_StandAngry_01_Low','DeathSource':'Death_Stand_R01','SitDown':'Trans_Stand_to_Sitting','SittingIdle':'Sitting_Breathing_01','SitRise':'Trans_Sitting_to_Stand'} if args.animal=='bear' else {'StandIdle':'observing','AlertIdle':'alerted','Walk':'walk','Run':'run','Feeding':'digging feeding','Sniffing':'sniffing','WoundInspect':'wound'})
rows=[]
for label,key in names.items():
 native=next(a for a in bpy.data.actions if ('|'+key+'|' in a.name if args.animal=='bear' else a.name.endswith('|'+key)) and not a.name.startswith(('NATIVE_','GROUND_')))
 a=native.copy();a.name='REVIEW_'+label;a.use_fake_user=True;assert tracks(a)==original[native.name];action(rig,a);action(root,None);root.location=(0,0,0);first,last=map(round,a.frame_range);samples=[]
 for j in range((last-first)*4+1):
  f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();floor=1e6
  for o in meshes:
   ev=o.evaluated_get(dg);floor=min(floor,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
  samples.append((f,max(0,.002-floor),floor))
 g=bpy.data.actions.new('REVIEW_GROUND_'+label);g.use_fake_user=True;action(root,g)
 for f,lift,_ in samples:root.location=(0,0,lift);root.keyframe_insert('location',frame=f)
 for l in g.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
 rows.append({'clip':label,'source_action':native.name,'source_action_sha256':tracks(native),'review_action':a.name,'ground_action':g.name,'first':first,'last':last,'source_fps':sc.render.fps/sc.render.fps_base,'quarter_samples':len(samples),'source_min_z':min(v[2] for v in samples),'max_root_lift':max(v[1] for v in samples),'contact_bound_status':'PASS_BELOW_12CM' if max(v[1] for v in samples)<.12 else 'FAILED_SOURCE_BOUND_RETAINED','status':'INSPECT_ONLY not classified as death/attack' if label=='WoundInspect' else 'PROPOSED original full library action'})
 print('NATIVE_ACTION_PREPARED',args.animal,label,len(samples),flush=True)
assert geometry()==protected and all(tracks(bpy.data.actions[n])==h for n,h in original.items())
action(rig,bpy.data.actions['REVIEW_StandIdle']);action(root,bpy.data.actions['REVIEW_GROUND_StandIdle']);sc.frame_set(1)
path=OUT/(args.animal+'_native_actions_r2.blend');assert not path.exists(),'Never overwrite frozen candidate';bpy.ops.wm.save_as_mainfile(filepath=str(path))
(OUT/(args.animal+'_prepare.json')).write_bytes((json.dumps({'animal':args.animal,'provenance':gate,'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':sha(path),'geometry_sha256':protected,'original_actions':original,'source_original_action_count':len(base['original_actions']),'clips':rows,'status':'PROPOSED offline human-authored library review; approved rest unchanged','boar_public_release':'BLOCKED'},indent=2)+'\n').encode())
