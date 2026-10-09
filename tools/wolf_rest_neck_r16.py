"""Protected R14 neck/head elevation overlay with unchanged body and facing."""
from pathlib import Path
import argparse, hashlib, json, math, sys
import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from check_asset_provenance import check

p = argparse.ArgumentParser()
p.add_argument('--inspect', action='store_true')
p.add_argument('--yaw', type=float)
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
source = ROOT/'work/wolf_rest_r14/wolf_rest_r14.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'a49d00860f787f486034aea9c19e4cf06ed5e43c2a8b35a481f4b0f77cf4bfab'
inputs = [Path(__file__), ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',
          ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',
          ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx']
gate = check({'input_sha256': {f.relative_to(ROOT).as_posix():
             hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}})
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
t = bpy.data.objects['RealisticWolf_TARGET']
root = bpy.data.objects['CONTACT_ROOT']
sc = bpy.context.scene

def action(o, a):
    o.animation_data_create(); o.animation_data.use_nla = False
    o.animation_data.action = a
    if a and a.slots: o.animation_data.action_slot = a.slots[0]

action(t, bpy.data.actions['NATIVE_LyingIdle'])
action(root, bpy.data.actions['GROUND_LyingIdle'])
sc.frame_set(1); bpy.context.view_layer.update()
names = ['Head', 'Neck1', 'Neck2', 'Neck3', 'LegFLAnkle', 'LegFRAnkle',
         'LegBLAnkle', 'LegBRAnkle']
landmarks = {n: {'head': list(t.matrix_world@t.pose.bones[n].head),
                 'tail': list(t.matrix_world@t.pose.bones[n].tail)} for n in names}
print('R14_LANDMARKS', json.dumps(landmarks), flush=True)
if args.inspect: raise SystemExit(0)
# The yaw already exists in protected R14; no new yaw is applied.
assert args.yaw in (None, 0)
axis = t.matrix_world.to_quaternion().inverted()@Vector((0, 0, 1))
weights = {'Neck1': 82.0, 'Neck2': 82.0, 'Neck3': 75.0, 'Head': 15.0}
records = []
for clip in ('LieDown', 'LyingIdle', 'Rise'):
    old = bpy.data.actions['NATIVE_'+clip]
    action(t, old); action(root, bpy.data.actions['GROUND_'+clip])
    snapshots = []
    first, last = map(int, old.frame_range)
    for f in range(first, last+1):
        sc.frame_set(f); bpy.context.view_layer.update()
        snapshots.append(({n: t.pose.bones[n].matrix_basis.copy() for n in weights},
                          {n: t.pose.bones[n].matrix.to_quaternion().copy() for n in weights}))
    old.name = 'BEFORE_R16_NATIVE_'+clip; old.use_fake_user = True
    new = old.copy(); new.name = 'NATIVE_'+clip; new.use_fake_user = True
    # Keep every non-neck/head channel byte-for-byte as copied from R14.
    for layer in new.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in list(bag.fcurves):
                    if any(fc.data_path == 'pose.bones["'+n+'"].rotation_quaternion' for n in weights):
                        bag.fcurves.remove(fc)
    action(t, new)
    previous_q = {}
    for f, (basis, rotations) in zip(range(first, last+1), snapshots):
        sc.frame_set(f)
        for n in weights: t.pose.bones[n].matrix_basis = basis[n]
        bpy.context.view_layer.update()
        # No sudden turn when entering/leaving rest. R14 is fully settled by f62.
        u = 1.0 if clip == 'LyingIdle' else ((f-1)/61 if clip == 'LieDown' else 1-(f-1)/65)
        u = min(1.0, max(0.0, u)); u = u*u*(3-2*u)
        for n, w in weights.items():
            bone = t.pose.bones[n]
            # Aim each original-length cervical segment more upright. Preserve
            # its existing horizontal heading; raise the head's muzzle too.
            current = t.matrix_world.to_quaternion()@rotations[n]@Vector((0, 1, 0))
            horizontal = current.copy(); horizontal.z = 0; horizontal.normalize()
            target = horizontal*math.cos(math.radians(w)) + Vector((0,0,1))*math.sin(math.radians(w))
            delta_world = current.rotation_difference(target)
            rig_q = t.matrix_world.to_quaternion()
            delta = rig_q.inverted()@delta_world@rig_q
            desired = Quaternion().slerp(delta, u)@rotations[n]
            # Rotate only, retaining the original translation and unit scale.
            parent = bone.parent.matrix.to_quaternion()@bone.parent.bone.matrix_local.to_quaternion().inverted()@bone.bone.matrix_local.to_quaternion()
            q = (parent.inverted()@desired).normalized()
            # q and -q encode the same pose, but linear native keys must stay
            # on one hemisphere or between-key interpolation flips the neck.
            if n in previous_q and q.dot(previous_q[n]) < 0: q.negate()
            previous_q[n] = q.copy()
            bone.rotation_quaternion = q
            bone.keyframe_insert('rotation_quaternion', frame=f, group=n)
            bpy.context.view_layer.update()
        records.append({'clip': clip, 'frame': f, 'yaw_weight': u,
                        'head_axis': list(t.matrix_world.to_3x3()@(t.pose.bones['Head'].tail-t.pose.bones['Head'].head))})
    for layer in new.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if any(fc.data_path == 'pose.bones["'+n+'"].rotation_quaternion' for n in weights):
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
action(t, bpy.data.actions['NATIVE_LyingIdle']); action(root, bpy.data.actions['GROUND_LyingIdle'])
sc.frame_set(1); sc.frame_start=1; sc.frame_end=127
out = ROOT/'work/wolf_rest_r16'; out.mkdir(parents=True, exist_ok=True)
path = out/'wolf_rest_r16.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(path))
(out/'head_overlay.json').write_bytes((json.dumps({'status': 'PROPOSED; visual review pending',
    'source_scene_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'scene_sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'provenance': gate,
    'yaw_degrees': args.yaw, 'neck_weights': weights, 'baseline_landmarks': landmarks,
    'frames': records}, indent=2)+'\n').encode())
