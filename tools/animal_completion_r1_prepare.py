"""Isolated fawn and whole-native-motion boar attack review candidates.

No production frame-table assumptions or changes to protected source scenes.
"""
from pathlib import Path
import sys,json,hashlib,ast,math,argparse
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['fawn','boarattack'],required=True);arg=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=ROOT/'work/animal_completion_r1'/arg.animal;assert not out.exists();out.mkdir(parents=True)
recipe=ROOT/'tools/animal_death_effects_r1_prepare.py'
files=[Path(__file__),recipe]+[p for family in (['deer_demo_r1'] if arg.animal=='fawn' else ['boar_personal_review_r1','pig_quaternius_r1']) for p in (ROOT/'assets_src'/family).rglob('*') if p.is_file()]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in files}})
tree=ast.parse(recipe.read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('action','tracks','geometry')],type_ignores=[]),str(recipe),'exec'))
base=next(x for x in json.loads((ROOT/'work/animal_death_effects_r1/prepare.json').read_text(encoding='utf-8'))['animals'] if x['animal']==('deer' if arg.animal=='fawn' else 'boar'))
src=ROOT/base['scene'];assert sha(src)==base['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=bpy.data.objects[base['rig']];root=bpy.data.objects['CONTACT_ROOT'];parts=[bpy.data.objects[n] for n in base['visible_body_parts']]
protected=geometry(list(bpy.data.objects.keys()));original={a.name:tracks(a) for a in bpy.data.actions};rows=[]
for n in ('DEFX_Arrow','DEFX_Blood','Chest_Arrow','Corpse_Pool'):
 if n in bpy.data.objects:bpy.data.objects[n].hide_render=True
def evaluate(a,f):
 action(rig,a);action(root,None);root.location=(0,0,0);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 return {p.name:p.matrix_basis.decompose() for p in rig.pose.bones}
def bake_pose(a,f,pose):
 action(rig,a)
 for b in rig.pose.bones:
  loc,q,s=pose[b.name];b.location=loc;b.rotation_mode='QUATERNION';b.rotation_quaternion=q;b.scale=s
  for path in ('location','rotation_quaternion','scale'):b.keyframe_insert(path,frame=f,group=b.name)
def linear(a):
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
def contact(a,label):
 action(rig,a);action(root,None);root.location=(0,0,0);f0,f1=map(round,a.frame_range);samples=[]
 for i in range((f1-f0)*4+1):
  f=f0+i/4;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();floor=min((o.evaluated_get(dg).matrix_world@v.co).z for o in parts for v in o.evaluated_get(dg).data.vertices);samples.append((f,max(0,.002-floor)))
 g=bpy.data.actions.new('COMPLETE_GROUND_'+label);g.use_fake_user=True;action(root,g)
 for f,z in samples:root.location=(0,0,z);root.keyframe_insert('location',frame=f)
 linear(g);return g,{'quarter_samples':len(samples),'max_root_lift':max(z for _,z in samples),'source_root_bound_status':'FAIL_RETAINED' if max(z for _,z in samples)>.12 else 'PASS'}
if arg.animal=='fawn':
 # Whole parent scaling preserves mesh topology/UV/weights and source rest rig.
 root.scale=(.58,)*3
 # Vertex attribute restricts procedural cream spots to the torso, not eyes/hooves.
 body=parts[0];attr=body.data.attributes.new('FAWN_TORSO','FLOAT','POINT')
 for v in body.data.vertices:
  attr.data[v.index].value=min(1,sum(g.weight for g in v.groups if body.vertex_groups[g.group].name in ('Pelvis','Spine1','Spine2','Chest')))
 for mat in body.data.materials:
  mat=mat.copy();body.data.materials[0]=mat;n=mat.node_tree.nodes;links=mat.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket
  coord=n.new('ShaderNodeTexCoord');vor=n.new('ShaderNodeTexVoronoi');vor.inputs['Scale'].default_value=19;vor.inputs['Randomness'].default_value=.82;links.new(coord.outputs['Generated'],vor.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.08;ramp.color_ramp.elements[0].color=(1,1,1,1);ramp.color_ramp.elements[1].position=.145;ramp.color_ramp.elements[1].color=(0,0,0,1);links.new(vor.outputs['Distance'],ramp.inputs[0])
  mask=n.new('ShaderNodeAttribute');mask.attribute_name='FAWN_TORSO';mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';links.new(mask.outputs['Fac'],mult.inputs[0]);links.new(ramp.outputs[0],mult.inputs[1])
  mix=n.new('ShaderNodeMixRGB');mix.name='Fawn torso cream spotting';mix.inputs[2].default_value=(.68,.49,.29,1);links.new(mult.outputs[0],mix.inputs[0]);links.new(old,mix.inputs[1]);links.new(mix.outputs[0],bs.inputs['Base Color'])
 clipmap={n:('QT_TRANSFER_'+n,'GROUND_'+n) for n in ('Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating','Death')}
 clipmap.update({n:('NATIVE_'+n,'GROUND_'+n) for n in ('LieDown','LyingIdle','Rise')})
 for label,(an,gn) in clipmap.items():
  source=bpy.data.actions[an];first,last=map(round,source.frame_range);a=source.copy();a.name='COMPLETE_'+label;a.use_fake_user=True;action(rig,a)
  # Bounded, constant relative juvenile head enlargement; whole source motion retained.
  head=rig.pose.bones['Head']
  for f in range(first,last+1):
   pose=evaluate(source,f);head.scale=pose['Head'][2]*1.10;action(rig,a);head.keyframe_insert('scale',frame=f,group='Head')
  linear(a);g,c=contact(a,label);rows.append({'clip':label,'review_action':a.name,'ground_action':g.name,'source_action':an,'source_action_sha256':original[an],'first':first,'last':last,**c})
 # Refit original ground splatter location/size to the actual juvenile final chest.
 death=next(r for r in rows if r['clip']=='Death');action(rig,bpy.data.actions[death['review_action']]);action(root,bpy.data.actions[death['ground_action']]);sc.frame_set(death['last']);bpy.context.view_layer.update()
 blood=bpy.data.objects['DEFX_Blood'];land=rig.matrix_world@rig.pose.bones['Chest'].head;land.z=.004;blood.location=land
 bg=bpy.data.actions['DEFX_BLOOD_GROW'].copy();bg.name='COMPLETE_BLOOD_GROW';bg.use_fake_user=True
 for l in bg.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.co.y*=.58;k.handle_left.y*=.58;k.handle_right.y*=.58
 action(blood,bg)
 assert all(bpy.data.objects[n].hide_render for n in ('Deer_Antler','Deer_Antler.001'))
else:
 intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text(encoding='utf-8'));assert intake['release_block']
 # Composite complete native poses, not disconnected rotations. No wound clip used.
 get=lambda key:next(a for a in bpy.data.actions if a.name.endswith('|'+key) and not a.name.startswith(('REVIEW','NATIVE','GROUND')))
 idle=get('observing');run=get('run');sniff=get('sniffing');stand=evaluate(idle,1);knots=[(1,stand),(16,evaluate(run,1))]
 for f in range(17,49):knots.append((f,evaluate(run,1+(f-16)%32)))
 knots += [(55,evaluate(sniff,217)),(73,evaluate(sniff,323)),(97,stand),(109,stand)]
 a=bpy.data.actions.new('COMPLETE_Attack');a.use_fake_user=True
 for f in range(1,110):
  left=max((k for k in knots if k[0]<=f),key=lambda k:k[0]);right=min((k for k in knots if k[0]>=f),key=lambda k:k[0]);u=0 if left[0]==right[0] else (f-left[0])/(right[0]-left[0]);u=u*u*(3-2*u)
  pose={n:(left[1][n][0].lerp(right[1][n][0],u),left[1][n][1].slerp(right[1][n][1],u),left[1][n][2].lerp(right[1][n][2],u)) for n in stand};bake_pose(a,f,pose)
 linear(a);g,c=contact(a,'Attack');rows=[{'clip':'Attack','review_action':a.name,'ground_action':g.name,'source_action':'Whole native observing + run + sniffing','source_actions':[idle.name,run.name,sniff.name],'first':1,'last':109,**c}]
assert all(tracks(bpy.data.actions[n])==h for n,h in original.items()),'Original curves changed'
assert geometry(list(bpy.data.objects.keys()))==protected,'Mesh/rest skeleton changed'
action(rig,bpy.data.actions[rows[0]['review_action']]);action(root,bpy.data.actions[rows[0]['ground_action']]);sc.frame_set(rows[0]['first']);sc.frame_start=rows[0]['first'];sc.frame_end=rows[0]['last']
scene=out/(arg.animal+'_r1.blend');bpy.ops.wm.save_as_mainfile(filepath=str(scene))
rec={'animal':arg.animal,'source':base['scene'],'source_sha256':sha(src),'scene':scene.relative_to(ROOT).as_posix(),'scene_sha256':sha(scene),'rig':rig.name,'parts':[o.name for o in parts],'fps':sc.render.fps/sc.render.fps_base,'original_actions':original,'protected_geometry':protected,'clips':rows,'provenance':gate,'public_release_blocked':arg.animal=='boarattack','status':'PROPOSED isolated art only; native carrier/frame mapping/export/live acceptance pending','fawn_adjustments':{'character_scale':.58,'head_relative_scale':1.10,'spots':'Procedural torso-only cream; original map retained'} if arg.animal=='fawn' else None}
(out/'prepare.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8',newline='\n');print('PREPARED',arg.animal,len(rows),flush=True)
