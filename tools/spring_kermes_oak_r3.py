"""Separate crown-compression/rebound candidate; preserve all unrelated R1 data.

Reuse the human-authored donor's complete branch-wind displacement as a coherent
flex field. Contact gives way, releases and damps; never animate a rigid crown
alone. This is authored contact motion, not a species-calibrated physics solver.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
import numpy as np
from mathutils import Vector,Quaternion,Matrix
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from kermes_oak_mesh import coords
from check_asset_provenance import check
SOURCE=ROOT/'work/kermes_oak_r1';OUT=ROOT/'work/kermes_oak_r3'
record=json.loads((SOURCE/'manifest.json').read_text());source=SOURCE/'lifecycle.blend'
assert record['scene_sha256']=='56544bb29059676fb256825c7ce348335281efc30304dfc0535c13867e27824f'
assert hashlib.sha256(source.read_bytes()).hexdigest()==record['scene_sha256']
check(record);OUT.mkdir(parents=True,exist_ok=True)
assert not (OUT/'lifecycle.blend').exists(),'Preserve prior R3 before another attempt'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.frame_set(24);bpy.context.view_layer.update()

def fingerprint(o):
    if o.type!='MESH':return None
    h=hashlib.sha256(coords(o.data.vertices).tobytes())
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks:h.update(k.name.encode());h.update(coords(k.data).tobytes())
    for uv in o.data.uv_layers:
        a=np.empty(len(uv.data)*2,dtype=np.float32);uv.data.foreach_get('uv',a);h.update(a.tobytes())
    for p in o.data.polygons:h.update(np.array(p.vertices,dtype=np.int32).tobytes())
    return h.hexdigest()

protected={o.name:fingerprint(o) for o in bpy.data.objects if o.type=='MESH' and o.get('tree_mode')!='fall'}
# Native8 poses must include contact, recoil and the complete final settle.
angle_keys={1:0,7:10,10:29,13:53,16:77,18:83,21:80.6,23:81.7,24:82,25:82}
spring_keys={1:0,12:0,15:-.28,18:-.72,21:.44,23:-.07,24:0,25:0}
axis=Vector((-1,1,0)).normalized();proof={}

def sample(keys,f):
    # Shape-preserving cubic Hermite: continuous speed, no overshoot into ground.
    x=np.array(list(keys),dtype=float);y=np.array(list(keys.values()),dtype=float)
    h=np.diff(x);d=np.diff(y)/h;m=np.zeros(len(x))
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0:
            w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
            m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    if f<=x[0]:return float(y[0])
    if f>=x[-1]:return float(y[-1])
    i=int(np.searchsorted(x,f)-1);t=(f-x[i])/h[i]
    return float((2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h[i]*m[i+1])
def transform(a,m):return a@np.array(m.to_3x3()).T+np.array(m.translation)

def components(mesh):
    parent=np.arange(len(mesh.vertices));edges=np.empty(len(mesh.edges)*2,dtype=np.int32)
    mesh.edges.foreach_get('vertices',edges)
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b in edges.reshape(-1,2):
        x,y=root(a),root(b)
        if x!=y:parent[y]=x
    roots=np.array([root(i) for i in range(len(parent))])
    return np.unique(roots,return_inverse=True)[1]

for stage,info in record['stages'].items():
    hp=Vector(info['hinge']);height=info['height_m'];clearance=.012*height/6.6
    matrix=lambda deg:Matrix.Translation(hp)@Quaternion(axis,math.radians(deg)).to_matrix().to_4x4()@Matrix.Translation(-hp)
    end=matrix(82);end_inv=np.array(end.to_3x3()).T
    trees=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage and o.get('tree_mode')=='fall']
    arrays={};fields={};final={};contact_deltas={};contact_values={};card_groups={};mapping={}
    for o in trees:
        basis=coords(o.data.shape_keys.key_blocks['Basis'].data)
        arrays[o.name]=basis;contact=o.data.shape_keys.key_blocks['CROWN_GROUND_CONTACT']
        contact_deltas[o.name]=coords(contact.data)-basis;contact_values[o.name]=contact.value
        evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
        final[o.name]=coords(mesh.vertices);evaluated.to_mesh_clear()
        standing=next(s for s in bpy.data.objects if s.type=='MESH' and s.get('growth_stage')==stage and s.get('tree_mode')=='standing' and s.get('role')==o['role'])
        base=coords(standing.data.shape_keys.key_blocks['Basis'].data)
        wind=coords(standing.data.shape_keys.key_blocks['SOURCE_WIND_25'].data)-base
        kd=KDTree(len(base))
        for i,p in enumerate(base):kd.insert(Vector(p),i)
        kd.balance();matches=[kd.find(Vector(p)) for p in basis]
        idx=np.array([m[1] for m in matches]);dist=np.array([m[2] for m in matches])
        # Cut-cap vertices are not donor vertices; leave their flex at zero.
        weight=np.clip((basis[:,2]-.20*height)/(.45*height),0,1)
        weight=weight*weight*(3-2*weight);weight[dist>.001]=0
        field=wind[idx]*weight[:,None]
        mapping[o.name]={'mapped_vertex_fraction':float((dist<.001).mean()),'max_nearest_distance_m':float(dist.max())}
        fields[o.name]=field
        if o['role']=='LEAVES':card_groups[o.name]=components(o.data)
    combined=np.concatenate(list(fields.values()));mean=combined.mean(axis=0)
    assert np.linalg.norm(mean)>1e-6,'No donor branch flex field'
    rotation=Vector(mean).rotation_difference(Vector(end_inv@np.array((0,0,1)))).to_matrix()
    largest=float(np.quantile(np.linalg.norm(combined,axis=1),.98));assert largest>1e-5
    for o in trees:fields[o.name]=(fields[o.name]@np.array(rotation).T)*(.035*height/largest)
    hinge=bpy.data.objects[stage+'_CUT_HINGE'];hinge.animation_data_clear()
    for f in range(1,26):
        hinge.rotation_axis_angle=(math.radians(sample(angle_keys,f)),*axis);hinge.keyframe_insert('rotation_axis_angle',frame=f)
    # Retain the original contact key and exact endpoint coefficient. Even tiny
    # endpoint rounding changed normals on compressed/near-degenerate faces.
    # New keys carry only residual flex/contact; all are zero at the handoff.
    for o in trees:
        o.data.shape_keys.animation_data_clear()
        o.data.shape_keys.key_blocks['CROWN_GROUND_CONTACT'].slider_max=1.2
    minima=[];max_flex=[];final_error=[]
    for f in range(1,26):
        angle=sample(angle_keys,f);m=matrix(angle);inv=np.array(m.to_3x3()).T;motion=sample(spring_keys,f)
        pose={}
        for o in trees:
            a=arrays[o.name];delta=contact_deltas[o.name]
            world=transform(a,m);projected=delta@np.array(m.to_3x3())[2,:];below=world[:,2]<clearance
            factor=float(np.max((clearance-world[below,2])/np.maximum(projected[below],1e-8))) if below.any() else 0
            factor=min(max(factor,0),1.12)
            target=a+delta*factor+fields[o.name]*motion
            # Integer poses can clear the ground while the rotating, linearly
            # interpolated contact surface dips through it between keys. A
            # small contact-only cushion covers that arc and damps to zero at
            # the protected final harvest pose; it does not lift the trunk.
            cushion=.030*height/6.6*min(1,max(0,(24-f)/3))
            z=transform(target,m)[:,2];lift=np.maximum(clearance+cushion-z,0)
            if o.name in card_groups:
                ids=card_groups[o.name];group_lift=np.zeros(ids.max()+1);np.maximum.at(group_lift,ids,lift);lift=group_lift[ids]
            target+=np.outer(lift,inv@np.array((0,0,1)))
            if f>=24:target=final[o.name].copy();factor=contact_values[o.name] # Exact preserved harvest handoff.
            target=target.astype(np.float32);pose[o.name]=target
            contact=o.data.shape_keys.key_blocks['CROWN_GROUND_CONTACT'];contact.value=factor;contact.keyframe_insert('value',frame=f)
            if f<24:
                residual=(a+(target-a-delta*factor)).astype(np.float32)
                key=o.shape_key_add(name=f'CONTACT_REBOUND_{f:02d}');key.data.foreach_set('co',residual.ravel())
                for at,value in [(max(1,f-1),0),(f,1),(min(25,f+1),0)]:
                    if at==f and value==0:continue
                    key.value=value;key.keyframe_insert('value',frame=at)
            max_flex.append(float(np.linalg.norm(fields[o.name]*motion,axis=1).max()))
            if f>=24:final_error.append(float(np.abs(target-final[o.name]).max()))
        minima.append(min(float(transform(a,m)[:,2].min()) for a in pose.values()))
        assert minima[-1]>=-1e-5,(stage,f,minima[-1])
    proof[stage]={'angles_degrees':[sample(angle_keys,f) for f in range(1,26)],'spring_weights':[sample(spring_keys,f) for f in range(1,26)],'ground_minimum_m':minima,'maximum_branch_flex_m':max(max_flex),'final_local_error_m':max(final_error),'original_final_contact_values':contact_values,'source_vertex_mapping':mapping}
for o in bpy.data.objects:
    if o.name in protected:assert fingerprint(o)==protected[o.name],('Unrelated tree changed',o.name)
    for data in (o,o.data.shape_keys if o.type=='MESH' else None):
        if data and data.animation_data and data.animation_data.action:
            for layer in data.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:k.interpolation='LINEAR'
record['spring_r3']={'base_scene_sha256':record['scene_sha256'],'scope':'fall only; original authored wind flex reoriented into contact/recoil','trunk_peak_degrees':83,'trunk_rebound_degrees':80.6,'final_degrees':82,'damped_secondary_settle':True,'profile':'shape-preserving cubic Hermite sampled at 25 poses; reduced branch flex and slower recoil','protected_geometry_hashes':protected,'proof':proof}
script=Path(__file__);record['input_sha256'][script.relative_to(ROOT).as_posix()]=hashlib.sha256(script.read_bytes()).hexdigest()
sc.frame_set(24);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lifecycle.blend'),compress=True)
record['scene_sha256']=hashlib.sha256((OUT/'lifecycle.blend').read_bytes()).hexdigest()
(OUT/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print('OAK_SPRING_R3',record['scene_sha256'],flush=True)
