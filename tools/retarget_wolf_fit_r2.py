"""Anatomical rest-offset rotation transfer; donor mesh/weights/UVs untouched.

This is a measured proposal, not a universal quadruped retargeter. All original
clips and the untouched imports remain separate. Geometry checks are diagnostic.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/wolf_demo_fit_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__)]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(inputs[0]),use_anim=True)
t=next(o for o in bpy.data.objects if o.type=='ARMATURE');mesh=next(o for o in bpy.data.objects if o.type=='MESH')
t.name='RealisticWolf_TARGET';mesh.name='RealisticWolf_MESH'
t.animation_data.use_nla=False;t.animation_data.action=None
for a in bpy.data.actions:a.use_fake_user=True
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(inputs[2]),use_anim=True)
s=next(o for o in bpy.data.objects if o not in before and o.type=='ARMATURE');s.name='QuaterniusWolf_SOURCE'
source_objects=[o for o in bpy.data.objects if o not in before]
source_actions={a.name.split('|')[-1]:a for a in bpy.data.actions if a.name.startswith('AnimalArmature|') and a.name.count('|')==1}
s.animation_data.use_nla=False
mapping={'Pelvis':'Back','Spine1':'Torso','Spine2':'Torso2','Chest':'Torso3','Neck1':'Neck1','Neck2':'Neck2','Neck3':'Neck3','Head':'Head',
         'Tail1':'Tail1','Tail2':'Tail4','Tail3':'Tail8'}
for side in ('L','R'):
    for k in range(1,4):mapping[f'Ear{side}{k}']=f'Ear{k}.{side}'
    mapping.update({f'LegF{side}Collarbone':f'FrontShoulder.{side}',f'LegF{side}1':f'FrontUpperLeg.{side}',
        f'LegF{side}2':f'FrontLowerLeg.{side}',f'LegF{side}3':f'FrontLowerLeg.{side}',f'LegF{side}Ankle':f'FF.{side}',
        f'LegB{side}1':f'BackLeg.{side}',f'LegB{side}2':f'BackUpperLeg.{side}',f'LegB{side}3':f'BackLowerLeg.{side}',f'LegB{side}Ankle':f'FFB.{side}'})
assert all(k in t.pose.bones and v in s.pose.bones for k,v in mapping.items())
T={b.name:b.matrix_local.copy() for b in t.data.bones};S={b.name:b.matrix_local.copy() for b in s.data.bones}
# Both snout/head lie at -Y; pelvis/tail at +Y, Z up. Compare actual landmarks.
assert T['Head'].translation.y<T['Pelvis'].translation.y and S['Head'].translation.y<S['Back'].translation.y
scale=(t.matrix_world@T['Pelvis'].translation).z/(s.matrix_world@S['Back'].translation).z
assert .3<scale<.7
mesh_signature=hashlib.sha256(json.dumps({'verts':[list(v.co) for v in mesh.data.vertices],
    'faces':[list(p.vertices) for p in mesh.data.polygons],'uv':[list(v.uv) for l in mesh.data.uv_layers for v in l.data],
    'weights':[[(g.group,g.weight) for g in v.groups] for v in mesh.data.vertices]},separators=(',',':')).encode()).hexdigest()
scene=bpy.context.scene;scene.render.fps=30
summary=[]
for clip,action in sorted(source_actions.items()):
    s.animation_data.action=action;s.animation_data.action_slot=action.slots[0]
    out=bpy.data.actions.new('QT_TRANSFER_'+clip);out.use_fake_user=True;t.animation_data.action=out
    for p in t.pose.bones:p.rotation_mode='QUATERNION'
    frames=range(math.floor(action.frame_range[0]),math.ceil(action.frame_range[1])+1)
    checks=[]
    for f in frames:
        scene.frame_set(f);bpy.context.view_layer.update()
        desired={}
        for p in t.pose.bones:
            rest=T[p.name]
            if p.parent:
                loc=(desired[p.parent.name]@T[p.parent.name].inverted()@rest).translation
                inherited=(desired[p.parent.name].to_quaternion()@T[p.parent.name].to_quaternion().inverted()@rest.to_quaternion())
            else:loc=rest.translation.copy();inherited=rest.to_quaternion()
            if p.name in mapping:
                src=mapping[p.name]
                delta=s.pose.bones[src].matrix.to_quaternion()@S[src].to_quaternion().inverted()
                rot=delta@rest.to_quaternion()
                if p.name=='Pelvis':
                    displacement=(s.pose.bones[src].matrix.translation-S[src].translation)*scale
                    loc+=t.matrix_world.inverted().to_3x3()@(s.matrix_world.to_3x3()@displacement)
            else:rot=inherited
            desired[p.name]=Matrix.LocRotScale(loc,rot,Vector((1,1,1)))
            p.matrix_basis=p.bone.convert_local_to_pose(desired[p.name],rest,
                parent_matrix=desired[p.parent.name] if p.parent else Matrix.Identity(4),
                parent_matrix_local=T[p.parent.name] if p.parent else Matrix.Identity(4),invert=True)
        bpy.context.view_layer.update()
        # Target bones must keep their original local location/length, except pelvis motion.
        local_max=max(p.location.length*t.matrix_world.to_scale().x for p in t.pose.bones if p.name not in ('Pelvis','Root'))
        assert local_max<.0001,(clip,f,'unexpected local translation',local_max)
        for p in t.pose.bones:
            p.keyframe_insert('rotation_quaternion',frame=f,group=p.name)
            p.keyframe_insert('location',frame=f,group=p.name)
            p.keyframe_insert('scale',frame=f,group=p.name)
        dg=bpy.context.evaluated_depsgraph_get();ev=mesh.evaluated_get(dg)
        pts=[ev.matrix_world@v.co for v in ev.data.vertices]
        assert len(pts)==len(mesh.data.vertices) and all(math.isfinite(x) for v in pts for x in v)
        checks.append({'frame':f,'min_z':min(v.z for v in pts),'max_z':max(v.z for v in pts),'local_translation_max_m':local_max})
    summary.append({'clip':clip,'source_action':action.name,'range':list(action.frame_range),'samples':checks})
    print('RETARGET',clip,len(checks),min(c['min_z'] for c in checks),flush=True)
for o in source_objects:
    o.hide_render=True;o.hide_set(True)
s.animation_data.action=None
t.animation_data.action=bpy.data.actions['QT_TRANSFER_Idle'];scene.frame_set(1)
scene.frame_start=1;scene.frame_end=101
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'wolf_retarget_r2.blend'))
record={'status':'PROPOSED, not approved; foot-contact and visual review pending','provenance':gate,
        'mapping':mapping,'root_translation_scale':scale,'mesh_uv_weights_signature':mesh_signature,
        'sources_preserved':True,'actions':summary,'scene_sha256':hashlib.sha256((OUT/'wolf_retarget_r2.blend').read_bytes()).hexdigest()}
(OUT/'retarget_r2.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
