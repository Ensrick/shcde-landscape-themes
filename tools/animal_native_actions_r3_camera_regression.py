"""Actual R2/R3 camera expressions: reproduce crop and check narrow correction."""
from pathlib import Path
import ast,bpy,json,sys,hashlib,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[Path(__file__),ROOT/'tools/animal_native_actions_r2_render.py',ROOT/'tools/animal_native_actions_r4_render.py'];gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
expr=[]
for path in inputs[1:]:
 tree=ast.parse(path.read_text());nodes=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Attribute) and isinstance(t.value,ast.Name) and t.value.id=='cam' and t.attr=='location' for t in n.targets)]
 node=max(nodes,key=lambda v:v.lineno);expr.append(compile(ast.Expression(node.value),str(path),'eval'))
prep=json.loads((ROOT/'work/animal_native_actions_r2/bear_prepare.json').read_text());src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene;meshes=[o for o in bpy.data.objects if o.type=='MESH']
for o,name in [(rig,'REVIEW_Walk'),(root,'REVIEW_GROUND_Walk')]:a=bpy.data.actions[name];o.animation_data.action=a;o.animation_data.action_slot=a.slots[0]
sc.frame_set(1);bpy.context.view_layer.update();hip=rig.pose.bones['RigPelvis'];origin=rig.matrix_world@hip.head;target=Vector((0,-.15,.8));d=bpy.data.cameras.new('CropRegression');cam=bpy.data.objects.new('CropRegression',d);sc.collection.objects.link(cam);d.type='ORTHO';d.ortho_scale=4.4;sc.camera=cam;sc.render.resolution_x=sc.render.resolution_y=384
sc.frame_set(45);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();points=[]
for o in meshes:ev=o.evaluated_get(dg);points.extend(ev.matrix_world@v.co for v in ev.data.vertices)
shift=(rig.matrix_world@hip.head)-origin;shift.z=0;follow=shift;rows=[]
for az in [45,135,225,315]:
 cam.rotation_euler=(math.radians(60),0,math.radians(az));verdict=[]
 for code in expr:
  cam.location=eval(code);bpy.context.view_layer.update();uv=[world_to_camera_view(sc,cam,v) for v in points];verdict.append({'crop_pass':all(.005<q.x<.995 and .005<q.y<.995 for q in uv),'uv_min':[min(q.x for q in uv),min(q.y for q in uv)],'uv_max':[max(q.x for q in uv),max(q.y for q in uv)]})
 rows.append({'azimuth':az,'baseline_r2':verdict[0],'candidate_r3':verdict[1]})
assert not rows[0]['baseline_r2']['crop_pass'],'Original witnessed failure must reproduce'
assert all(r['candidate_r3']['crop_pass'] for r in rows),'Same threshold, all witness facings'
assert sha(src)==prep['scene_sha256'],'Read-only source preserved'
(ROOT/'work/animal_native_actions_r2/camera_red_green_r3.json').write_bytes((json.dumps({'provenance':gate,'status':'PASS actual renderer expression regression; no native/live acceptance','witness':'Bear Walk source frame45','original_scene_sha256':sha(src),'horizontal_native_motion':list(follow),'views':rows},indent=2)+'\n').encode())
print('R2_RED_R3_GREEN',rows,flush=True)
