"""Review-only bounded root contact lift, after the original-length IK fit."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/wolf_demo_fit_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__),ROOT/'tools/contact_wolf_fit_r3.py',ROOT/'tools/retarget_wolf_fit_r2.py']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
bpy.ops.wm.open_mainfile(filepath=str(OUT/'wolf_retarget_r3.blend'),load_ui=False,use_scripts=False)
t=bpy.data.objects['RealisticWolf_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH'];sc=bpy.context.scene
root=bpy.data.objects.new('CONTACT_ROOT',None);sc.collection.objects.link(root);t.parent=root
root.animation_data_create();root.animation_data.use_nla=False
records=[]
for action in list(bpy.data.actions):
    if not action.name.startswith('QT_TRANSFER_'):continue
    clip=action.name.removeprefix('QT_TRANSFER_');t.animation_data.action=action;t.animation_data.action_slot=action.slots[0]
    ground=bpy.data.actions.new('GROUND_'+clip);ground.use_fake_user=True;root.animation_data.action=ground
    checks=[]
    for j in range(int((action.frame_range[1]-action.frame_range[0])*4)+1):
        f=float(action.frame_range[0])+j*.25;root.location=(0,0,0)
        sc.frame_set(int(f),subframe=f-int(f));root.location=(0,0,0);bpy.context.view_layer.update()
        ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());pts=[ev.matrix_world@v.co for v in ev.data.vertices];minimum=min(v.z for v in pts)
        # 1mm positive margin avoids tiny interpolation drift. No lateral correction.
        lift=max(0,.001-minimum);assert lift<.17,(clip,f,lift)
        root.location.z=lift;root.keyframe_insert('location',frame=f)
        checks.append({'frame':f,'raw_min_z':minimum,'lift':lift})
    # Linear root motion avoids Bezier overshoot between contact samples.
    for layer in ground.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    verified=[]
    for j in range(int((action.frame_range[1]-action.frame_range[0])*8)+1):
        f=float(action.frame_range[0])+j*.125;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());pts=[ev.matrix_world@v.co for v in ev.data.vertices]
        assert len(pts)==8447 and all(math.isfinite(x) for p in pts for x in p)
        minimum=min(v.z for v in pts);assert minimum>=-.00401,(clip,f,minimum)
        verified.append({'frame':f,'min_z':minimum})
    records.append({'clip':clip,'quarter_frame_lifts':checks,'eighth_frame_checks':verified})
    print('GROUNDED',clip,len(verified),max(c['lift'] for c in checks),min(c['min_z'] for c in verified),flush=True)
t.animation_data.action=bpy.data.actions['QT_TRANSFER_Idle'];root.animation_data.action=bpy.data.actions['GROUND_Idle'];sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'wolf_retarget_r4.blend'))
(OUT/'retarget_r4.json').write_bytes((json.dumps({'status':'PROPOSED, author motion approval pending; not installed','provenance':gate,'actions':records,'scene_sha256':hashlib.sha256((OUT/'wolf_retarget_r4.blend').read_bytes()).hexdigest()},indent=2)+'\n').encode())
