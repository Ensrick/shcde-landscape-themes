"""Separate full-body CC0 pig Death donor probe; never replace an approved scene."""
from pathlib import Path
import bpy, sys, json, hashlib, ast
from mathutils import Matrix, Quaternion, Vector
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
helper=ROOT/'tools/bear_boar_prepare_r1.py'
inputs=[Path(__file__),helper]+list((ROOT/'assets_src/pig_quaternius_r1').iterdir())+list((ROOT/'assets_src/boar_personal_review_r1').iterdir())
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():sha(f) for f in inputs}})
intake=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text()); assert intake['release_block']
tree=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('geometry','tracks','action')],type_ignores=[]),str(helper),'exec'))
source=ROOT/'assets_src/pig_quaternius_r1/Pig.blend'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
sc=bpy.context.scene;donor=next(o for o in bpy.data.objects if o.type=='ARMATURE');native=bpy.data.actions['Death'];action(donor,native)
assert list(native.frame_range)==[0.0,26.0] and sc.render.fps/sc.render.fps_base==24
names=list(donor.pose.bones.keys()); snapshots=[]
# Source rig IK and all body motion are evaluated together, not raw channels copied.
for k in range(66):
    f=k*24/60;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
    evaluated=donor.evaluated_get(bpy.context.evaluated_depsgraph_get())
    snapshots.append({name:(evaluated.matrix_world@evaluated.pose.bones[name].matrix).copy() for name in names})
native_hash=tracks(native);source_hash=sha(source)
out=ROOT/'work/animal_native_actions_r2/boar_death_probe_r3';out.mkdir(parents=True,exist_ok=True)
prep=json.loads((ROOT/'work/animal_native_actions_r2/boar_prepare.json').read_text()); src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');root=bpy.data.objects['CONTACT_ROOT'];meshes=[o for o in bpy.data.objects if o.type=='MESH']
protected=geometry();original={a.name:tracks(a) for a in bpy.data.actions}
action(rig,bpy.data.actions['REVIEW_StandIdle']);action(root,None);root.location=(0,0,0);sc.frame_set(1);bpy.context.view_layer.update()
modes={b.name:b.rotation_mode for b in rig.pose.bones}
basis={b.name:b.matrix_basis.copy() for b in rig.pose.bones};world={b.name:(rig.matrix_world@b.matrix).copy() for b in rig.pose.bones}
mapping={'Hips':'Body','Spine':'Back','Spine1':'Shoulders','Neck':'Neck','Head':'Head'}
for side in ('LEFT','RIGHT'):
    suffix='.L' if side=='LEFT' else '.R'
    mapping.update({side+'_Clavicle_AuxSHJnt':'FrontLeg'+suffix,
                    side+'_FrontLeg_HipSHJnt':'FrontUpLeg'+suffix,
                    side+'_FrontLeg_KneeSHJnt':'FrontLowLeg'+suffix,
                    side+'_FrontLeg_AnkleSHJnt':'FrontFoot'+suffix,
                    side+'_HindLeg_HipSHJnt':'BackUpLeg'+suffix,
                    side+'_HindLeg_Knee1SHJnt':'BackLowLeg'+suffix,
                    side+'_HindLeg_AnkleSHJnt':'BackFoot'+suffix})
assert all(k in rig.pose.bones and v in names for k,v in mapping.items())
assert not any(b.constraints for b in rig.pose.bones), 'Unexpected target constraints require a different route'
ratio=world['Hips'].translation.z/snapshots[0]['Body'].translation.z
candidate=bpy.data.actions.new('PROBE_PIG_DEATH_COMPLETE');candidate.use_fake_user=True;action(rig,candidate)
ordered=sorted(mapping,key=lambda n:len(rig.pose.bones[n].parent_recursive));previous={};scale_error=0;loc_error=0
for k,snapshot in enumerate(snapshots):
    f=k+1;sc.frame_set(f)
    for b in rig.pose.bones:
        b.matrix_basis=basis[b.name]
    bpy.context.view_layer.update()
    for name in ordered:
        b=rig.pose.bones[name];sname=mapping[name]
        delta=snapshot[sname].to_quaternion()@snapshots[0][sname].to_quaternion().inverted()
        desired=rig.matrix_world.to_quaternion().inverted()@(delta@world[name].to_quaternion())
        parent=(b.parent.matrix@b.parent.bone.matrix_local.inverted()) if b.parent else Matrix.Identity(4)
        base=(parent@b.bone.matrix_local).to_quaternion()
        q=base.inverted()@desired
        if name in previous and q.dot(previous[name])<0:q.negate()
        if b.rotation_mode=='QUATERNION':b.rotation_quaternion=q
        elif b.rotation_mode=='AXIS_ANGLE':
            axis,angle=q.to_axis_angle();b.rotation_axis_angle=(angle,*axis)
        else:b.rotation_euler=q.to_euler(b.rotation_mode,b.rotation_euler)
        previous[name]=q.copy();bpy.context.view_layer.update()
    displacement=(snapshot['Body'].translation-snapshots[0]['Body'].translation)*ratio
    hip=rig.pose.bones['Hips'];parent=(hip.parent.matrix@hip.parent.bone.matrix_local.inverted()) if hip.parent else Matrix.Identity(4)
    axes=(rig.matrix_world@parent@hip.bone.matrix_local).to_3x3()
    hip.location+=axes.inverted()@displacement
    for b in rig.pose.bones:
        scale_error=max(scale_error,(b.scale-basis[b.name].to_scale()).length)
        if b.name!='Hips':loc_error=max(loc_error,(b.location-basis[b.name].translation).length)
        b.keyframe_insert('rotation_quaternion' if b.rotation_mode=='QUATERNION' else ('rotation_axis_angle' if b.rotation_mode=='AXIS_ANGLE' else 'rotation_euler'),frame=f)
        if b.name=='Hips':b.keyframe_insert('location',frame=f)
    print('DONOR_FULL_BODY_BAKED',f,flush=True)
assert scale_error<1e-5 and loc_error<1e-5 and modes=={b.name:b.rotation_mode for b in rig.pose.bones}
for layer in candidate.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
samples=[]
for k in range(261):
    f=1+k*.25;sc.frame_set(int(f),subframe=f-int(f));root.location=(0,0,0);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();minimum=1e6
    for o in meshes:
        ev=o.evaluated_get(dg);minimum=min(minimum,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
    samples.append((f,max(0,.002-minimum),minimum))
g=bpy.data.actions.new('PROBE_PIG_DEATH_CONTACT');g.use_fake_user=True;action(root,g)
for f,lift,_ in samples:root.location=(0,0,lift);root.keyframe_insert('location',frame=f)
for layer in g.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
assert geometry()==protected and all(tracks(bpy.data.actions[n])==v for n,v in original.items()) and sha(src)==prep['scene_sha256'] and sha(source)==source_hash
sc.frame_set(1);path=out/'boar_pig_death_probe.blend';assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path))
record={'animal':'boar','provenance':gate,'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':sha(path),'original_scene':prep['scene'],'original_scene_sha256':prep['scene_sha256'],'geometry_sha256':protected,'original_actions':original,
        'donor':{'source':source.relative_to(ROOT).as_posix(),'sha256':source_hash,'action':'Death','action_sha256':native_hash,'fps':24,'first':0,'last':26,'evaluated_bones':names,'mapping':mapping,'translation_scale':ratio},
        'rotation_modes_preserved':modes,'scale_error':scale_error,'non_root_translation_error':loc_error,'status':'UNREVIEWED full-body donor probe; no replacement or motion acceptance; boar personal preview only',
        'clips':[{'clip':'DeathSource','source_action':'Quaternius Pig.blend::Death (full-body retarget probe)','review_action':candidate.name,'ground_action':g.name,'first':1,'last':66,'source_fps':60,'quarter_samples':261,'source_min_z':min(x[2] for x in samples),'max_root_lift':max(x[1] for x in samples),'contact_bound_status':'PASS_BELOW_12CM' if max(x[1] for x in samples)<.12 else 'FAILED_SOURCE_BOUND_RETAINED'}]}
(out/'prepare.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print('COMPLETE_BOAR_DEATH_PROBE',record['scene_sha256'],record['clips'],flush=True)
