"""Reopen exact native candidates: preserved body/actions, complete review projection/floor."""
from pathlib import Path
import bpy, sys, json, hashlib, ast, argparse, math
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_asset_provenance import check
p = argparse.ArgumentParser(); p.add_argument('--animal', choices=['bear', 'boar'], required=True)
p.add_argument('--prepare',type=Path);p.add_argument('--output',type=Path);p.add_argument('--banks', nargs='+', required=True); args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
helper = ROOT/'tools/bear_boar_prepare_r1.py'
gate = check({'input_sha256': {f.relative_to(ROOT).as_posix(): sha(f) for f in (Path(__file__), helper)}})
tree = ast.parse(helper.read_text()); exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('geometry', 'tracks', 'action')], type_ignores=[]), str(helper), 'exec'))
base = ROOT/'work/animal_native_actions_r2'
prep = json.loads((args.prepare or (base/(args.animal+'_prepare.json'))).read_text())
scene = ROOT/prep['scene']; assert sha(scene) == prep['scene_sha256']
bpy.ops.wm.open_mainfile(filepath=str(scene), load_ui=False, use_scripts=False)
sc=bpy.context.scene; rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); root=bpy.data.objects['CONTACT_ROOT']; meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert 'rotation_modes_preserved' not in prep or prep['rotation_modes_preserved']=={b.name:b.rotation_mode for b in rig.pose.bones}
assert geometry()==prep['geometry_sha256']
assert all(tracks(bpy.data.actions[n])==v for n,v in prep['original_actions'].items())
assert all(tracks(bpy.data.actions[r['review_action']])==r['source_action_sha256'] for r in prep['clips'] if 'source_action_sha256' in r)
assert all('source_action_sha256' in r or 'donor' in prep for r in prep['clips'])
data=bpy.data.cameras.new('ReopenedAudit'); cam=bpy.data.objects.new('ReopenedAudit', data); sc.collection.objects.link(cam); sc.camera=cam
data.type='ORTHO'; data.ortho_scale=4.4 if args.animal=='bear' else 2.4
sc.render.resolution_x=sc.render.resolution_y=384; sc.render.resolution_percentage=100
target=Vector((0,-.15,.8 if args.animal=='bear' else .42))
hip=rig.pose.bones['RigPelvis' if args.animal=='bear' else 'Hips']
rows=[]; last_clip=None; minimum=1e9; uv_min=np.array([1e9,1e9]); uv_max=-uv_min
for bank_name in args.banks:
    path=base/bank_name/'manifest.json'; m=json.loads(path.read_text()); assert m['scene_sha256']==prep['scene_sha256'] and not m['pilot']
    clip_names=list(dict.fromkeys(r['clip'] for r in m['frames']))
    for clip in clip_names:
        fit=next((x for x in m.get('complete_action_framing',[]) if x['clip']==clip),None)
        data.ortho_scale=fit['complete_action_fitted_ortho_scale'] if fit else (4.4 if args.animal=='bear' else 2.4)
        r=next(r for r in prep['clips'] if r['clip']==clip); action(rig,bpy.data.actions[r['review_action']]); action(root,bpy.data.actions[r['ground_action']])
        sc.frame_set(r['first']); bpy.context.view_layer.update(); origin=rig.matrix_world@hip.head
        used=[v for v in m['frames'] if v['clip']==clip]
        count=0; local_min=1e9; lo=np.array([1e9,1e9]); hi=-lo
        for sample in used:
            f=sample['frame']; sc.frame_set(int(f), subframe=f-int(f)); bpy.context.view_layer.update()
            follow=(rig.matrix_world@hip.head)-origin; follow.z=0
            if clip not in ('Walk','Run'): follow=Vector((0,0,0))
            cam.rotation_euler=(math.radians(60),0,math.radians(sample['azimuth'])); cam.location=target+follow+cam.rotation_euler.to_quaternion()@Vector((0,0,20)); bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get(); clouds=[]
            for o in meshes:
                ev=o.evaluated_get(dg); a=np.empty(len(ev.data.vertices)*3,dtype=np.float32); ev.data.vertices.foreach_get('co',a)
                mat=np.array(ev.matrix_world); clouds.append(a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
            cloud=np.concatenate(clouds); floor=float(cloud[:,2].min()); assert floor>=.0018,(clip,f,'Floor',floor)
            # Orthographic projection is affine. Sample the real Blender projector
            # basis and check every vertex, rather than approximating mesh bounds.
            zero=np.array(world_to_camera_view(sc,cam,Vector((0,0,0))))[:2]
            basis=np.array([np.array(world_to_camera_view(sc,cam,Vector(v)))[:2]-zero for v in ((1,0,0),(0,1,0),(0,0,1))])
            uv=cloud@basis+zero; mn=uv.min(axis=0); mx=uv.max(axis=0)
            assert np.all(mn>.005) and np.all(mx<.995),(clip,f,sample['azimuth'],'Crop',mn,mx)
            count+=1; local_min=min(local_min,floor); lo=np.minimum(lo,mn); hi=np.maximum(hi,mx)
        rows.append({'clip':clip,'render_bank':bank_name,'manifest_sha256':sha(path),'rendered_view_samples_checked':count,'min_z':local_min,'uv_min':lo.tolist(),'uv_max':hi.tolist(),'source_bound_status':r['contact_bound_status']})
        print('AUDITED_NATIVE_ACTION',args.animal,clip,count,flush=True)
assert geometry()==prep['geometry_sha256'] and all(tracks(bpy.data.actions[n])==v for n,v in prep['original_actions'].items()) and sha(scene)==prep['scene_sha256']
out={'status':'PASS reopened saved scene at every displayed source-frame/view; original geometry/actions exact. No live/native-state acceptance.', 'provenance':gate, 'recipe_sha256':sha(Path(__file__)), 'scene':prep['scene'],'scene_sha256':sha(scene),'original_geometry_sha256':prep['geometry_sha256'],'original_actions_checked':len(prep['original_actions']),'candidate_type':'full-body donor retarget, not original action copy' if 'donor' in prep else 'exact original action copy','actions':rows,'preserved_source_bound_failures':[r['clip'] for r in prep['clips'] if r['contact_bound_status']=='FAILED_SOURCE_BOUND_RETAINED'],'coverage_limit':'Native eight-facings export, all fractional contacts, cadence/age/alternate mapping and live behavior remain open.'}
destination=(args.output or (base/(args.animal+('_donor' if 'donor' in prep else '')+'_reopened_audit_r6.json'))).resolve();assert destination.is_relative_to(ROOT) and not destination.exists(),'Never overwrite an audit receipt'
destination.write_bytes((json.dumps(out,indent=2)+'\n').encode())
