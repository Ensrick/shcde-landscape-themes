"""Preserve approved R1, increase bending 1.9x and add continuous crown response."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,sys,shutil
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from tree_mesh import coords
trees=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['pine01','pine02','pine03','cypress01','cypress02','cypress03']
for tree in trees:
    source=HERE/f'candidates/forest_r1/{tree}';out=HERE/f'candidates/forest_r2/{tree}';out.mkdir(parents=True,exist_ok=True)
    report=json.loads((source/'manifest.json').read_text())
    assert hashlib.sha256((source/'lifecycle.blend').read_bytes()).hexdigest()==report['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source/'lifecycle.blend'),load_ui=False,use_scripts=False)
    seen=set();motion={}
    for obj in list(bpy.data.objects):
        if obj.type!='MESH' or obj.get('tree_mode')!='standing':continue
        mesh=obj.data
        if mesh.as_pointer() in seen:continue
        seen.add(mesh.as_pointer());basis=coords(mesh.shape_keys.key_blocks['Basis'].data)
        key=mesh.shape_keys.key_blocks['WIND_EXCURSION'];delta=coords(key.data)-basis
        key.data.foreach_set('co',(basis+delta*1.9).astype(np.float32).ravel())
        stage=obj['growth_stage'];height=report['stages'][stage]['height_m']
        weight=np.clip((basis[:,2]/height-.10)/.90,0,1)**2
        response=obj.shape_key_add(name='CROWN_RESPONSE');response.slider_min=-1;response.slider_max=1
        # One field for wood/caps/leaves: no detached shaking cards. Lateral
        # response and a small branch lift make gusts more than a rigid lean.
        secondary=np.zeros_like(basis)
        secondary[:,0]=-.035*height*weight
        secondary[:,1]=.060*height*weight
        secondary[:,2]=.012*height*weight*np.sin(basis[:,0]*1.4)
        response.data.foreach_set('co',(basis+secondary).astype(np.float32).ravel())
        for frame in range(1,26):
            response.value=.65*math.sin(2*math.pi*(frame-1)/24)
            response.keyframe_insert('value',frame=frame)
        for fc in mesh.shape_keys.animation_data.action.fcurves:
            for point in fc.keyframe_points:point.interpolation='LINEAR'
        movement=float(np.linalg.norm(delta*1.9*1.2,axis=1).max())
        motion[stage]=max(motion.get(stage,0),movement)
    # Withered helpers originally shared standing geometry. Detach the data to
    # retain their original quiet, wind-neutral pose and prevent helper drift.
    for obj in [o for o in bpy.data.objects if o.type=='MESH' and o.get('tree_mode')=='withered']:
        obj.data=obj.data.copy();obj.data.shape_keys.animation_data_clear()
        for key in obj.data.shape_keys.key_blocks:
            if key.name!='Basis':key.value=0
    bpy.context.scene.frame_set(13);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'lifecycle.blend'),compress=True)
    report['prior_scene_sha256']=report['scene_sha256'];report['scene_sha256']=hashlib.sha256((out/'lifecycle.blend').read_bytes()).hexdigest()
    report['wind_multiplier']=2.4*1.9;report['primary_peak_to_peak_metres']=motion
    report['secondary_motion']='Continuous lateral crown response, 0.65*sin(2*pi*pose/24), base 10% pinned'
    report['status']='stronger wind for installed tree candidate; fall and harvest unchanged'
    (out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    raw=HERE/f'review/forest_r2/{tree}/_frames';raw.mkdir(parents=True,exist_ok=True)
    for old in (HERE/f'review/forest_r1/{tree}/_frames').glob('*.png'):
        if old.name.startswith(('fall_','harvest_','helpers_')):shutil.copy2(old,raw/old.name)
    print('STRONGER_WIND_READY',tree,motion,flush=True)
