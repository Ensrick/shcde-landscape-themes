"""Prepare original native rest clips and measured floor contact; no retarget.

Preserve every original mesh, UV, weight, rest bone and native action. Boar
personal-review-only permission is rechecked before loading the native scene.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/bear_boar_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text(encoding='utf-8'))
assert intake['permitted_intended_use'].startswith('Local personal') and intake['release_block']
inputs=[Path(__file__)]+list((ROOT/'assets_src/bear_wildmesh_r1').iterdir())+list((ROOT/'assets_src/boar_personal_review_r1').iterdir())
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def tracks(a):
 return hashlib.sha256(json.dumps([(f.data_path,f.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in f.keyframe_points]) for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves],separators=(',',':')).encode()).hexdigest()
def geometry():
 return hashlib.sha256(json.dumps({'m':{o.name:{'v':[list(v.co) for v in o.data.vertices],'p':[list(p.vertices) for p in o.data.polygons],'uv':[[list(v.uv) for v in l.data] for l in o.data.uv_layers],'w':[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices],'groups':list(o.vertex_groups.keys())} for o in bpy.data.objects if o.type=='MESH'},'r':{o.name:[(b.name,b.parent.name if b.parent else None,[list(v) for v in b.matrix_local]) for b in o.data.bones] for o in bpy.data.objects if o.type=='ARMATURE'}},separators=(',',':')).encode()).hexdigest()
records=[]
for animal,names in [('bear',{'LieDown':'Trans_Stand_to_Lying','LyingIdle':'Lying_Breathing_01','Rise':'Trans_Lying_to_Stand'}),('boar',{'LieDown':'laydown','LyingIdle':'sleeping','Rise':'wake up'})]:
 src=OUT/(animal+'_source_r1.blend');bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');meshes=[o for o in bpy.data.objects if o.type=='MESH'];original={a.name:tracks(a) for a in bpy.data.actions};protected=geometry()
 rig.data.pose_position='POSE';root=bpy.data.objects.new('CONTACT_ROOT',None);sc.collection.objects.link(root)
 for o in list(bpy.data.objects):
  if o!=root and not o.parent:
   m=o.matrix_world.copy();o.parent=root;o.matrix_world=m
 # Relink and pack the verified original image bytes; retain original UV sets.
 images=[]
 for im in bpy.data.images:
  path=Path(bpy.path.abspath(im.filepath).replace('\\','/'))
  assert path.exists(),(im.name,path)
  im.filepath=str(path);im.reload();im.pack();images.append({'name':im.name,'source':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if p:p.inputs['Roughness'].default_value=.82;p.inputs['Metallic'].default_value=0
  if animal=='boar' and 'Hair' in m.name:
   image=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE');m.node_tree.links.new(image.outputs['Alpha'],p.inputs['Alpha']);m.surface_render_method='DITHERED'
 copies={};clips=[];endpoints={}
 for clip,key in names.items():
  a=next(a for a in bpy.data.actions if ('|'+key+'|' in a.name if animal=='bear' else a.name.split('|')[-1]==key))
  copy=a.copy();copy.name='NATIVE_'+clip;copy.use_fake_user=True;copies[clip]=copy
  assert tracks(copy)==original[a.name];action(rig,copy);action(root,None);rows=[];first,last=map(lambda v:round(v),copy.frame_range)
  for j in range((last-first)*4+1):
   f=first+j*.25;sc.frame_set(int(f),subframe=f-int(f));root.location=(0,0,0);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();floor=1e6
   for o in meshes:
    ev=o.evaluated_get(dg);floor=min(floor,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
   lift=max(0,.002-floor);rows.append((f,lift,floor))
  ground=bpy.data.actions.new('GROUND_'+clip);ground.use_fake_user=True;action(root,ground)
  for f,lift,_ in rows:root.location=(0,0,lift);root.keyframe_insert('location',frame=f)
  for l in ground.layers:
   for s in l.strips:
    for bag in s.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
  clips.append({'clip':clip,'source_action':a.name,'range':list(copy.frame_range),'first':first,'last':last,'samples':len(rows),'original_min_z':min(v[2] for v in rows),'max_root_contact_m':max(v[1] for v in rows),'floor_contact_status':'PASS_BOUNDED' if max(v[1] for v in rows)<.12 else 'FAILED_EXCESSIVE_SOURCE_PENETRATION'})
  for f,label in [(first,'start'),(last,'end')]:
   sc.frame_set(f);bpy.context.view_layer.update();ev=meshes[0].evaluated_get(bpy.context.evaluated_depsgraph_get());endpoints[(clip,label)]=[ev.matrix_world@v.co for v in ev.data.vertices]
 joins={name:max((v-w).length for v,w in zip(endpoints[x],endpoints[y])) for name,x,y in [('down_rest',('LieDown','end'),('LyingIdle','start')),('rest_loop',('LyingIdle','end'),('LyingIdle','start')),('rest_rise',('LyingIdle','end'),('Rise','start'))]}
 assert geometry()==protected and all(tracks(bpy.data.actions[n])==h for n,h in original.items())
 action(rig,copies['LyingIdle']);action(root,bpy.data.actions['GROUND_LyingIdle']);sc.frame_set(1)
 sc.frame_start=1;sc.frame_end=round(copies['LyingIdle'].frame_range[1])
 path=OUT/(animal+'_rest_r1.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
 report={'animal':animal,'source':src.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'fps':sc.render.fps/sc.render.fps_base,'original_actions':original,'protected_geometry':protected,'images':images,'clips':clips,'joins_max_vertex_error_m':joins,'status':'PROPOSED; actual native motion, source joins/known rig quality require review','release_allowed':animal=='bear'}
 records.append(report);print('NATIVE_REST_PREPARE',animal,report['fps'],joins,[(c['clip'],c['max_root_contact_m']) for c in clips],flush=True)
(OUT/'prepare_r1.json').write_bytes((json.dumps({'provenance':gate,'animals':records},indent=2)+'\n').encode())
