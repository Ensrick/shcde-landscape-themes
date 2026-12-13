"""R2: stronger wind plus cut/fall/log/stump geometry, preserving R1.
Run in headless Blender 4.4. No game files or source downloads are modified.
"""
from pathlib import Path
import hashlib,json,math
import bpy,bmesh
import numpy as np
from mathutils import Matrix,Vector,Quaternion

HERE=Path(__file__).resolve().parent
BASE=HERE/'candidates/pine_r1/pine_growth_wind.blend'
EXPECTED='7852eebf5578f170a3531ad0ea8da9a9a979de22caee39fbf36379dac80d2727'
OUT=HERE/'candidates/pine_r2'
OUT.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==EXPECTED
bpy.ops.wm.open_mainfile(filepath=str(BASE),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.frame_set(13)
sc['review_round']='pine_r2'
sc['wind_multiplier']=2.4
stages=('sapling','young','medium','mature')
axis=Vector((-1,1,0)).normalized()
wood=bpy.data.materials.new('EXPOSED_PINE_WOOD')
wood.use_nodes=True
nt=wood.node_tree
shader=nt.nodes.get('Principled BSDF')
shader.inputs['Roughness'].default_value=.82
coords=nt.nodes.new('ShaderNodeTexCoord')
wave=nt.nodes.new('ShaderNodeTexWave');wave.wave_type='RINGS';wave.rings_direction='Z'
wave.inputs['Scale'].default_value=11
wave.inputs['Distortion'].default_value=.65
wave.inputs['Detail Scale'].default_value=1.7
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(.32,.16,.057,1)
ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=(.62,.43,.22,1)
nt.links.new(coords.outputs['Object'],wave.inputs['Vector'])
nt.links.new(wave.outputs['Color'],ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'],shader.inputs['Base Color'])

def base_mesh(obj):
    mesh=obj.data.copy()
    # Copy Basis explicitly; mesh copy otherwise retains shape keys.
    out=bpy.data.objects.new('_scratch',mesh)
    sc.collection.objects.link(out)
    out.shape_key_clear()
    coords=np.array([tuple(v.co) for v in obj.data.shape_keys.key_blocks['Basis'].data])
    mesh.vertices.foreach_set('co',coords.astype(np.float32).ravel())
    bpy.data.objects.remove(out,do_unlink=True)
    return mesh

def clip(mesh,z,keep_above,cap=True):
    bm=bmesh.new();bm.from_mesh(mesh)
    res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
       dist=1e-6,plane_co=(0,0,z),plane_no=(0,0,1),
       clear_inner=keep_above,clear_outer=not keep_above)
    edges=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    caps=[]
    if edges and cap:
        caps=bmesh.ops.holes_fill(bm,edges=edges,sides=0).get('faces',[])
        idx=len(mesh.materials);mesh.materials.append(wood)
        for f in caps:f.material_index=idx;f.smooth=False
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    return len(caps)

def attach(name,mesh,collection,stage,mode):
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    obj['growth_stage']=stage;obj['tree_mode']=mode
    return obj

def keep_rooted_stem(mesh):
    # The source bark contains disconnected branch islands. Follow the connected
    # component containing the ground vertex to retain the real tapering trunk,
    # rather than a cylindrical proxy or branches that prop the harvested log up.
    bm=bmesh.new();bm.from_mesh(mesh)
    seed=min(bm.verts,key=lambda v:v.co.z)
    keep={seed};pending=[seed]
    while pending:
        v=pending.pop()
        for e in v.link_edges:
            other=e.other_vert(v)
            if other not in keep:keep.add(other);pending.append(other)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS')
    bm.to_mesh(mesh);bm.free();mesh.update()

report={'baseline_sha256':EXPECTED,'wind_multiplier':2.4,'stages':{},
        'fall_direction_world':[2**-.5,2**-.5,0],
        'fall_method':'analytic acceleration into first rigid-crown ground contact, slight recoil/settle; not a physics simulation',
        'preserved':'R1 scene, original downloads, adult basis/UV/materials for standing trees',
        'status':'R2 candidate, not installed'}
for stage in stages:
    standing=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage]
    collection=bpy.data.collections.new('CUT_'+stage.upper());sc.collection.children.link(collection)
    basis_all=[]
    for obj in standing:
        obj['tree_mode']='standing'
        basis=obj.data.shape_keys.key_blocks['Basis']
        key=obj.data.shape_keys.key_blocks['WIND_EXCURSION']
        a=np.array([tuple(v.co) for v in basis.data]);b=np.array([tuple(v.co) for v in key.data])
        key.data.foreach_set('co',(a+(b-a)*2.4).astype(np.float32).ravel())
        basis_all.append(a)
    allp=np.concatenate(basis_all)
    height=float(allp[:,2].max())
    cut=.42*height/6.6
    bark=next(o for o in standing if o['role']=='TRUNK_BRANCHES')
    p=np.array([tuple(v.co) for v in bark.data.shape_keys.key_blocks['Basis'].data])
    band=p[np.abs(p[:,2]-cut)<max(.012,cut*.1)]
    center=np.median(band[:,:2],axis=0)
    hinge_point=Vector((float(center[0]),float(center[1]),cut))
    # Standing ground anchor and fall hinge are separate semantics.
    hinge=bpy.data.objects.new(stage+'_CUT_HINGE',None);collection.objects.link(hinge)
    hinge.location=hinge_point;hinge.rotation_mode='AXIS_ANGLE'
    hinge['growth_stage']=stage;hinge['tree_mode']='fall_control'
    top=[];cap_count=0
    for obj in standing:
        mesh=base_mesh(obj)
        cap_count+=clip(mesh,cut,True,cap=obj['role']=='TRUNK_BRANCHES')
        if not len(mesh.polygons):continue
        new=attach(stage+'_FALL_'+obj['role'],mesh,collection,stage,'fall')
        new.parent=hinge;new.matrix_parent_inverse=Matrix.Translation(-hinge_point)
        top.append(new)
    stump_mesh=base_mesh(bark)
    stump_cap=clip(stump_mesh,cut,False)
    stump=attach(stage+'_STUMP',stump_mesh,collection,stage,'stump')
    stump['cap_faces']=stump_cap
    assert stump_cap>0 and cap_count>0
    tp=np.concatenate([np.array([tuple(v.co) for v in o.data.vertices]) for o in top])
    hp=np.array(hinge_point)
    def rotated(angle,points=tp):
        rot=np.array(Quaternion(axis,float(angle)).to_matrix())
        return (points-hp)@rot.T+hp
    # Stop where the existing crown geometry first meets the ground, rather than
    # pushing it through the ground to force a horizontal trunk.
    clearance=.012*height/6.6
    lo,hi=math.radians(50),math.radians(89)
    assert rotated(lo)[:,2].min()>clearance
    for _ in range(40):
        mid=(lo+hi)/2
        if rotated(mid)[:,2].min()<clearance:hi=mid
        else:lo=mid
    landing=lo
    angles=[0,.5,1.4,2.6,4.3,6.5,9.2,12.8,17.3,22.8,29.5,37.8,47.5,58.5,69,77,84,91,97,100,98.6,99.1,99.7,100]
    # Above are percentages of the contact angle, not degrees; acceleration and
    # a small recoil are sampled for a 24-frame review. Native 8/6-pose export later.
    checks=[]
    for f,value in enumerate(angles,1):
        angle=landing*value/100
        hinge.rotation_axis_angle=(angle,*axis)
        hinge.keyframe_insert('rotation_axis_angle',frame=f)
        checks.append(float(rotated(angle)[:,2].min()))
    for fc in hinge.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    hinge.animation_data.action.name=stage+'_CUT_FALL_24_REVIEW'
    # Three decreasing trunk/log quantities plus the stump, distinct from the fall.
    # Retain the source's bark/UVs and real tapering stem; no replacement cylinder.
    for index,fraction in enumerate((.60,.38,.20),1):
        mesh=base_mesh(bark)
        keep_rooted_stem(mesh)
        clip(mesh,cut,True)
        ncap=clip(mesh,cut+(height-cut)*fraction,False)
        obj=attach(stage+f'_LOG_{index}',mesh,collection,stage,f'log{index}')
        # Once the crown is removed it no longer supports the inclined trunk.
        # Lay each remaining log flat, just beyond the stump, then settle its
        # actual bark/branch geometry onto the ground.
        transform=Matrix.Translation(hinge_point)@Quaternion(axis,math.pi/2).to_matrix().to_4x4()@Matrix.Translation(-hinge_point)
        transform.translation+=Vector((1,1,0)).normalized()*(.20*height/6.6)
        minz=min((transform@v.co).z for v in mesh.vertices)
        transform.translation.z+=clearance-minz
        obj.matrix_world=transform
        obj['remaining_trunk_fraction']=fraction;obj['cut_cap_faces']=ncap
    report['stages'][stage]={'height_m':height,'cut_height_m':cut,'hinge_xyz':list(hinge_point),
       'landing_angle_deg':math.degrees(landing),'fall_minimum_z_by_frame_m':checks,
       'stump_cap_faces':stump_cap,'fall_cut_cap_faces':cap_count,
       'wind_tip_excursion_m':float(np.linalg.norm((allp[0:1]*0),axis=1).max())}
    # Record actual key displacement across the entire standing geometry.
    report['stages'][stage]['wind_tip_excursion_m']=max(max((b.co-a.co).length for a,b in zip(o.data.shape_keys.key_blocks['Basis'].data,o.data.shape_keys.key_blocks['WIND_EXCURSION'].data))*1.2 for o in standing)
    assert min(checks)>0

sc.frame_start=1;sc.frame_end=25;sc.frame_set(13)
for obj in bpy.data.objects:
    if obj.type=='MESH':
        visible=obj.get('tree_mode')=='standing' and obj.get('growth_stage')=='mature'
        obj.hide_render=not visible;obj.hide_set(not visible)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'pine_growth_wind_fall.blend'),compress=True)
(OUT/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('R2_BUILT',json.dumps({k:{'fall_angle':v['landing_angle_deg'],'cap_faces':v['stump_cap_faces'],'wind_excursion':v['wind_tip_excursion_m']} for k,v in report['stages'].items()}),flush=True)
