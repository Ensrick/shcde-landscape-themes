"""Fit paws to source trajectories with target's original lengths and skin.

Separate R3 proposal: use Blender IK to resolve the extra target leg joints.
No mesh/weight/bone-rest edits. Source-backed full-body rotations retained.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/wolf_demo_fit_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__),ROOT/'tools/retarget_wolf_fit_r2.py']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
bpy.ops.wm.open_mainfile(filepath=str(OUT/'wolf_retarget_r2.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;t=bpy.data.objects['RealisticWolf_TARGET'];s=bpy.data.objects['QuaterniusWolf_SOURCE'];mesh=bpy.data.objects['RealisticWolf_MESH']
s.hide_set(False)
ratio=json.loads((OUT/'retarget_r2.json').read_text())['root_translation_scale']
limbs=[]
for side in ('L','R'):
    for fore in (True,False):
        target=f'Leg{"F" if fore else "B"}{side}3';ankle=f'Leg{"F" if fore else "B"}{side}Ankle';source=f'IK{"Front" if fore else "Back"}Leg.{side}'
        empty=bpy.data.objects.new('PAW_TARGET_'+target,None);sc.collection.objects.link(empty)
        con=t.pose.bones[target].constraints.new('IK');con.name='Source_Paw_ThreeBone';con.target=empty;con.chain_count=3;con.use_tail=True;con.use_stretch=False;con.iterations=128
        rest_t=t.matrix_world@t.data.bones[ankle].head_local;rest_s=s.matrix_world@s.data.bones[source].head_local
        limbs.append((target,source,empty,rest_t,rest_s))
records=[]
actions=[a for a in bpy.data.actions if a.name.startswith('QT_TRANSFER_')]
for action in actions:
    clip=action.name.removeprefix('QT_TRANSFER_');t.animation_data.action=action;t.animation_data.action_slot=action.slots[0]
    src=bpy.data.actions['AnimalArmature|'+clip];s.animation_data.action=src;s.animation_data.action_slot=src.slots[0]
    poses=[];checks=[]
    for f in range(int(action.frame_range[0]),int(action.frame_range[1])+1):
        sc.frame_set(f);bpy.context.view_layer.update()
        for name,bone,empty,rest_t,rest_s in limbs:
            empty.location=rest_t+(s.matrix_world@s.pose.bones[bone].head-rest_s)*ratio
        bpy.context.view_layer.update()
        poses.append((f,{p.name:p.matrix.copy() for p in t.pose.bones}))
        ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());pts=[ev.matrix_world@v.co for v in ev.data.vertices]
        assert len(pts)==8447 and all(math.isfinite(x) for p in pts for x in p)
        errors={name:(t.matrix_world@t.pose.bones[name].tail-empty.location).length for name,_,empty,_,_ in limbs}
        checks.append({'frame':f,'min_z':min(p.z for p in pts),'max_paw_target_error_m':max(errors.values()),'paw_errors':errors})
    # Bake evaluated IK matrices in a separate action; strip live constraints after all sampling.
    for name,_,_,_,_ in limbs:t.pose.bones[name].constraints['Source_Paw_ThreeBone'].influence=0
    original=action.name;action.name='RAW_ROTATION_'+clip
    baked=bpy.data.actions.new(original);baked.use_fake_user=True;t.animation_data.action=baked
    for f,matrices in poses:
        for p in t.pose.bones:
            rest=p.bone.matrix_local
            p.matrix_basis=p.bone.convert_local_to_pose(matrices[p.name],rest,parent_matrix=matrices[p.parent.name] if p.parent else __import__('mathutils').Matrix.Identity(4),parent_matrix_local=p.parent.bone.matrix_local if p.parent else __import__('mathutils').Matrix.Identity(4),invert=True)
            p.keyframe_insert('location',frame=f,group=p.name);p.keyframe_insert('rotation_quaternion',frame=f,group=p.name);p.keyframe_insert('scale',frame=f,group=p.name)
    for name,_,_,_,_ in limbs:t.pose.bones[name].constraints['Source_Paw_ThreeBone'].influence=1
    records.append({'clip':clip,'checks':checks});print('PAW_FIT',clip,min(c['min_z'] for c in checks),max(c['max_paw_target_error_m'] for c in checks),flush=True)
for name,_,empty,_,_ in limbs:
    t.pose.bones[name].constraints.remove(t.pose.bones[name].constraints['Source_Paw_ThreeBone']);bpy.data.objects.remove(empty,do_unlink=True)
s.animation_data.action=None;s.hide_set(True)
t.animation_data.action=bpy.data.actions['QT_TRANSFER_Idle'];sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'wolf_retarget_r3.blend'))
(OUT/'retarget_r3.json').write_bytes((json.dumps({'status':'PROPOSED contact-fit; review complete clips before use','provenance':gate,'root_translation_scale':ratio,'actions':records,'scene_sha256':hashlib.sha256((OUT/'wolf_retarget_r3.blend').read_bytes()).hexdigest()},indent=2)+'\n').encode())
