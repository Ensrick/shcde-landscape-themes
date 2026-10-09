"""Separate arrow/blood candidates; source death curves and body geometry unchanged."""
from pathlib import Path
import bpy, sys, json, hashlib, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out=ROOT/'work/animal_death_effects_r1';inventory=json.loads((out/'inventory.json').read_text(encoding='utf-8'))
inputs=[Path(__file__)]
for folder in ('wolf_demo_r1','deer_demo_r1','bear_wildmesh_r1','boar_personal_review_r1','pig_quaternius_r1'):
 inputs.extend(p for p in (ROOT/'assets_src'/folder).rglob('*') if p.is_file())
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text(encoding='utf-8'))
assert intake['permitted_intended_use'].startswith('Local personal') and intake['release_block']

def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def tracks(a):
 return hashlib.sha256(json.dumps([(f.data_path,f.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in f.keyframe_points]) for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves],separators=(',',':')).encode()).hexdigest()
def geometry(names):
 return hashlib.sha256(json.dumps({o.name:({'v':[list(v.co) for v in o.data.vertices],'p':[list(p.vertices) for p in o.data.polygons],'uv':[[list(v.uv) for v in l.data] for l in o.data.uv_layers],'w':[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices],'groups':list(o.vertex_groups.keys())} if o.type=='MESH' else {'bones':[(b.name,b.parent.name if b.parent else None,[list(v) for v in b.matrix_local]) for b in o.data.bones]}) for o in bpy.data.objects if o.name in names and o.type in ('MESH','ARMATURE')},separators=(',',':')).encode()).hexdigest()
def cloud(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [ev.matrix_world@v.co for v in ev.data.vertices]
def surface(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[list(p.vertices) for p in ev.data.polygons],all_triangles=False)
def material(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.85;return m
def mesh(name,verts,faces,mats,indices=None):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update();o=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(o)
 for m in mats:data.materials.append(m)
 if indices:
  for p,i in zip(data.polygons,indices):p.material_index=i
 return o
records=[]
for rec in inventory['animals']:
 animal=rec['animal'];src=ROOT/rec['scene'];assert sha(src)==rec['scene_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);sc=bpy.context.scene;rig=bpy.data.objects[rec['rig']];root=bpy.data.objects['CONTACT_ROOT']
 names=list(bpy.data.objects.keys());protected=geometry(names);original={a.name:tracks(a) for a in bpy.data.actions}
 parts=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render];body=next((o for o in parts if 'BODY' in o.name or 'MESH' in o.name),parts[0])
 for old in ('Chest_Arrow','Corpse_Pool'):
  if old in bpy.data.objects:action(bpy.data.objects[old],None);bpy.data.objects[old].hide_render=True
 a=bpy.data.actions[rec['body_action']];g=bpy.data.actions[rec['ground_action']];action(rig,a);action(root,g);first,last=map(round,a.frame_range)
 chest={'wolf':'Chest','deer':'Chest','stag':'Chest','bear':'RigChest','boar':'Spine1'}[animal];bone=rig.pose.bones[chest]
 sc.frame_set(first);bpy.context.view_layer.update();points=cloud(body);lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));size=hi-lo
 length=max(size.x,size.y);arrow_length=min(.42,length*.18);radius=arrow_length*.013
 # Raycast the actual evaluated upper thorax; never use the wrist/rig origin as a surface.
 center=rig.matrix_world@bone.head;center.z-=size.z*.12;tree=surface(body)
 arrow_trials=[];best=None
 for side in (-1,1):
  hit=tree.ray_cast(Vector((center.x+side*length*2,center.y,center.z)),Vector((-side,0,0)),length*4)
  assert hit[0] is not None,(animal,'thorax ray miss')
  entry=hit[0];direction=Vector((side,.18,.22)).normalized();tip=entry-direction*radius*2
  # Bind-space coordinates give exact rigid bone attachment through every posed frame.
  convert=rig.data.bones[chest].matrix_local@bone.matrix.inverted()@rig.matrix_world.inverted()
  tip_bind=convert@tip;end_bind=convert@(entry+direction*arrow_length)
  min_z=1e9;dist=0
  for j in range((last-first)*2+1):
   f=first+j*.5;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();pose=rig.matrix_world@bone.matrix@rig.data.bones[chest].matrix_local.inverted()
   tp=pose@tip_bind;ep=pose@end_bind;min_z=min(min_z,tp.z,ep.z);nearest=surface(body).find_nearest(tp)
   dist=max(dist,nearest[3] if nearest[3] is not None else 1e9)
  trial={'side':side,'shaft_min_z':min_z,'maximum_entry_surface_distance':dist,'entry_world_first':list(entry),'direction_world_first':list(direction)};arrow_trials.append(trial)
  if best is None or min_z>best[0]:best=(min_z,side,entry,direction,tip_bind,end_bind,dist)
  sc.frame_set(first);bpy.context.view_layer.update()
 assert best[0]>-.0041,(animal,'both arrow sides penetrate floor',arrow_trials)
 _,side,entry,direction,tip_bind,end_bind,dist=best
 assert dist<length*.075,(animal,'arrow detached from chest',dist,length)
 # Original simple wooden shaft plus two crossed feather fins. No third-party prop.
 x=direction.cross(Vector((0,0,1))).normalized();y=direction.cross(x).normalized();world=[];faces=[];indices=[]
 for pos in (entry-direction*radius*2,entry+direction*arrow_length):
  for k in range(8):world.append(pos+radius*(x*math.cos(k*math.tau/8)+y*math.sin(k*math.tau/8)))
 for k in range(8):faces.append((k,(k+1)%8,(k+1)%8+8,k+8));indices.append(0)
 faces.extend([tuple(range(7,-1,-1)),tuple(range(8,16))]);indices.extend([0,0])
 for axis in (x,y):
  start=entry+direction*arrow_length*.77;end=entry+direction*arrow_length
  i=len(world);world.extend([start-axis*radius,end-axis*radius*4,end+axis*radius*4,start+axis*radius]);faces.append(tuple(range(i,i+4)));indices.append(1)
 bind=rig.data.bones[chest].matrix_local@bone.matrix.inverted()@rig.matrix_world.inverted()
 arrow=mesh('DEFX_Arrow',[bind@v for v in world],faces,[material('DEFX_Wood',(.16,.085,.03)),material('DEFX_Feather',(.48,.43,.34))],indices)
 arrow.parent=rig;arrow.matrix_parent_inverse=Matrix.Identity(4);arrow.matrix_basis=Matrix.Identity(4)
 group=arrow.vertex_groups.new(name=chest);group.add(list(range(len(world))),1,'REPLACE');mod=arrow.modifiers.new('Rigid thorax bind','ARMATURE');mod.object=rig
 # Pool/splatter is world-ground anchored beneath the final chest, independent of root lifting.
 sc.frame_set(last);bpy.context.view_layer.update();land=rig.matrix_world@bone.head;land.z=.004
 rng=random.Random('blood-'+animal);verts=[];faces=[];pool_radius=length*.16
 for cx,cy,r in [(0,0,pool_radius)]+[(rng.uniform(-1.6,1.6)*pool_radius,rng.uniform(-1.2,1.2)*pool_radius,pool_radius*rng.uniform(.055,.16)) for _ in range(11)]:
  base=len(verts);verts.append((cx,cy,0));n=24 if base==0 else 8
  for k in range(n):
   t=k*math.tau/n;rr=r*rng.uniform(.8,1.12);verts.append((cx+rr*math.cos(t),cy+rr*.76*math.sin(t),0))
  for k in range(n):faces.append((base,base+1+k,base+1+(k+1)%n))
 blood=mesh('DEFX_Blood',verts,faces,[material('DEFX_Blood',(.19,.006,.004))]);blood.location=land
 blood_action=bpy.data.actions.new('DEFX_BLOOD_GROW');blood_action.use_fake_user=True;action(blood,blood_action)
 onset=first+(last-first)*.45;full=first+(last-first)*.86
 for f,s in [(first,0),(onset,0),(onset+1,.15),(full,1),(last,1)]:blood.scale=(s,s,s);blood.keyframe_insert('scale',frame=f)
 for l in blood_action.layers:
  for st in l.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
 tint=[]
 if animal=='bear':
  for m in body.data.materials:
   if m.name not in ('Material_001','Material_003'):continue
   n=m.node_tree.nodes['Principled BSDF'];link=n.inputs['Base Color'].links[0];node=m.node_tree.nodes.new('ShaderNodeMixRGB');node.name='DEFX_DarkBrown';node.blend_type='MULTIPLY';node.inputs[0].default_value=1;node.inputs[2].default_value=(.48,.34,.24,1)
   origin=(link.from_node.name,link.from_socket.name);m.node_tree.links.new(link.from_socket,node.inputs[1]);m.node_tree.links.new(node.outputs[0],n.inputs['Base Color']);tint.append({'material':m.name,'original_link':origin,'linear_multiplier':[.48,.34,.24],'maps_preserved':True})
 assert geometry(names)==protected and all(tracks(bpy.data.actions[n])==h for n,h in original.items()),animal
 arrow.hide_render=True;blood.hide_render=False;sc.frame_set(last);bpy.context.view_layer.update();sc.frame_start=first;sc.frame_end=last
 path=out/(animal+'_death_effects_r1.blend');assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path))
 report={**rec,'source_scene':rec['scene'],'source_sha256':rec['scene_sha256'],'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':sha(path),'original_objects':names,'protected_geometry':protected,'original_actions':original,'visible_body_parts':[o.name for o in parts],
 'first':first,'last':last,'same_body_action_both_routes':a.name,'same_ground_action_both_routes':g.name,'body_action_sha256':tracks(a),'arrow_bone':chest,'arrow_length_world':arrow_length,'arrow_trials':arrow_trials,'chosen_side':side,'arrow_entry_surface_distance_max':dist,'blood_ground_world':list(land),'blood_onset':onset,'blood_full':full,'bear_material_tint':tint,'status':'PROPOSED; offline arrow/blood/material review, not exported/installed','release_blocked':animal=='boar'}
 records.append(report);print('PREPARED',animal,'arrow',arrow_length,'side',side,'entry distance',dist,flush=True)
(out/'prepare.json').write_bytes((json.dumps({'provenance':gate,'animals':records},indent=2)+'\n').encode())
