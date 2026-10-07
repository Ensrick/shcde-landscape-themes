"""Finish felling: upper crown flexes at ground contact while trunk settles flat.

Standing meshes, wind samples, materials, stump and camera lights are protected.
This is a separate editable contact shape, not raster warping or a ragdoll.
"""
from pathlib import Path
import hashlib,json,math,shutil,sys
import bpy
import numpy as np
from mathutils import Matrix,Vector,Quaternion
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from kermes_oak_mesh import coords
OUT=ROOT/'work/kermes_oak_r1';p=OUT/'manifest.json';record=json.loads(p.read_text());scene=OUT/'lifecycle.blend'
assert hashlib.sha256(scene.read_bytes()).hexdigest()==record['scene_sha256'];assert not record.get('fall_finish')
shutil.copy2(scene,OUT/'lifecycle_before_fall.blend');shutil.copy2(p,OUT/'manifest_before_fall.json')
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
axis=Vector((-1,1,0)).normalized();landing=math.radians(82)
percents=[0,.5,1.4,2.6,4.3,6.5,9.2,12.8,17.3,22.8,29.5,37.8,47.5,58.5,69,77,84,91,97,100,98.6,99.1,99.7,100]
def transform(points,m):
    mat=np.array(m);return points@mat[:3,:3].T+mat[:3,3]
proof={}
protected={o.name:hashlib.sha256(coords(o.data.vertices).tobytes()).hexdigest() for o in bpy.data.objects if o.type=='MESH' and o.get('tree_mode') in ('standing','stump','withered')}
for stage,info in record['stages'].items():
    hp=Vector(info['hinge']);clearance=.012*info['height_m']/6.6
    def matrix(angle):return Matrix.Translation(hp)@Quaternion(axis,angle).to_matrix().to_4x4()@Matrix.Translation(-hp)
    tops=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage and o.get('tree_mode')=='fall']
    points=np.concatenate([coords(o.data.vertices) for o in tops]);end=matrix(landing);invrot=np.array(end.to_3x3()).T
    lift=np.maximum(clearance-transform(points,end)[:,2],0);delta=np.outer(lift,invrot@np.array((0,0,1)))
    factors=[];minimum=[]
    for percent in percents:
        m=matrix(landing*percent/100);wp=transform(points,m);dz=delta@np.array(m.to_3x3())[2,:];below=wp[:,2]<clearance
        factor=float(np.max((clearance-wp[below,2])/np.maximum(dz[below],1e-8))) if below.any() else 0
        factor=min(max(factor,0),1.00001);factors.append(factor)
        minimum.append(float((wp[:,2]+dz*factor).min()));assert minimum[-1]>=-1e-5
    start=0
    for o in tops:
        a=coords(o.data.vertices);count=len(a);o.shape_key_add(name='Basis');key=o.shape_key_add(name='CROWN_GROUND_CONTACT');key.slider_max=1.1
        key.data.foreach_set('co',(a+delta[start:start+count]).astype(np.float32).ravel());start+=count
        for f,value in enumerate(factors,1):key.value=value;key.keyframe_insert('value',frame=f)
    hinge=bpy.data.objects[stage+'_CUT_HINGE'];hinge.animation_data_clear()
    for f,percent in enumerate(percents,1):hinge.rotation_axis_angle=(landing*percent/100,*axis);hinge.keyframe_insert('rotation_axis_angle',frame=f)
    for entry in info['harvest']:
        if entry['kind']!='crown':continue
        objs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage and o.get('tree_mode')==entry['mode']]
        m=matrix(landing);rot=np.array(m.to_3x3()).T
        for o in objs:
            a=coords(o.data.vertices);z=transform(a,m)[:,2];a+=np.outer(np.maximum(clearance-z,0),rot@np.array((0,0,1)))
            o.data.vertices.foreach_set('co',a.astype(np.float32).ravel());o.data.update();o.matrix_world=m
        entry['ground_min_z_m']=min(float(transform(coords(o.data.vertices),m)[:,2].min()) for o in objs);assert entry['ground_min_z_m']>=-1e-5
    info['first_contact_degrees']=info['landing_angle_degrees'];info['landing_angle_degrees']=82
    proof[stage]={'per_pose_ground_min':minimum,'ground_factors':factors,'standing_preserved':True}
for o in bpy.data.objects:
    if o.type=='MESH' and o.name in protected:assert protected[o.name]==hashlib.sha256(coords(o.data.vertices).tobytes()).hexdigest()
    for data in (o, o.data.shape_keys if o.type=='MESH' else None):
        if data and data.animation_data and data.animation_data.action:
            for layer in data.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:k.interpolation='LINEAR'
record['fall_finish']={'before_scene_sha256':record['scene_sha256'],'landing_degrees':82,'ground':proof,'protected_geometry_hashes':protected}
bpy.context.scene.frame_set(13);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(scene),compress=True)
record['scene_sha256']=hashlib.sha256(scene.read_bytes()).hexdigest();script=Path(__file__);record['input_sha256'][script.relative_to(ROOT).as_posix()]=hashlib.sha256(script.read_bytes()).hexdigest()
p.write_text(json.dumps(record,indent=2)+'\n');print('OAK_FALL_FINISHED',record['scene_sha256'])
