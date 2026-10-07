"""Independently reopen R1/R3; sample actual equipped geometry through contact."""
from pathlib import Path
import hashlib,json,math,sys
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from kermes_oak_mesh import coords
from check_asset_provenance import check
BASE=ROOT/'work/kermes_oak_r1';OUT=ROOT/'work/kermes_oak_r3'
record=json.loads((OUT/'manifest.json').read_text());provenance=check(record)
assert hashlib.sha256((OUT/'lifecycle.blend').read_bytes()).hexdigest()==record['scene_sha256']
assert hashlib.sha256((BASE/'lifecycle.blend').read_bytes()).hexdigest()==record['spring_r3']['base_scene_sha256']

def evaluated(o,dg):
    obj=o.evaluated_get(dg);mesh=obj.to_mesh();a=coords(mesh.vertices).astype(np.float64)
    a=a@np.array(obj.matrix_world.to_3x3()).T+np.array(obj.matrix_world.translation)
    obj.to_mesh_clear();return a

def normals(o,dg):
    obj=o.evaluated_get(dg);mesh=obj.to_mesh()
    a=np.array([tuple(c.vector) for c in mesh.corner_normals]);obj.to_mesh_clear();return a

def appearance():
    materials={}
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nodes={n.name:{s.name:list(s.default_value) if hasattr(s.default_value,'__len__') else s.default_value for s in n.inputs if hasattr(s,'default_value') and isinstance(s.default_value,(float,int,bpy.types.bpy_prop_array))} for n in m.node_tree.nodes}
        materials[m.name]={'nodes':nodes,'links':[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links]}
    lights={o.name:{'loc':list(o.location),'rot':list(o.rotation_euler),'energy':o.data.energy,'color':list(o.data.color)} for o in bpy.data.objects if o.type=='LIGHT'}
    return {'materials':materials,'lights':lights}

bpy.ops.wm.open_mainfile(filepath=str(BASE/'lifecycle.blend'),load_ui=False,use_scripts=False)
original_appearance=appearance();preserved={};final={};final_normals={};topology={}
for f in (1,13,24,25):
    bpy.context.scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        if o.get('tree_mode')!='fall':preserved[o.name,f]=evaluated(o,dg)
        elif f==24:final[o.name]=evaluated(o,dg);final_normals[o.name]=normals(o,dg);topology[o.name]=(len(o.data.vertices),len(o.data.polygons))
bpy.ops.wm.open_mainfile(filepath=str(OUT/'lifecycle.blend'),load_ui=False,use_scripts=False)
assert appearance()==original_appearance,'Materials or lighting changed'
errors=[]
for f in (1,13,24,25):
    bpy.context.scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!='MESH' or o.get('tree_mode')=='fall':continue
        error=float(np.abs(evaluated(o,dg)-preserved[o.name,f]).max());errors.append(error)
        assert error<1e-6,('Unrelated evaluated geometry changed',o.name,f,error)
rows=[];max_final_error=0;max_normal_error=0
for f in np.linspace(1,25,97):
    bpy.context.scene.frame_set(int(f),subframe=float(f%1));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();minimum=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.get('tree_mode')!='fall':continue
        assert topology[o.name]==(len(o.data.vertices),len(o.data.polygons))
        a=evaluated(o,dg);assert np.isfinite(a).all();z=float(a[:,2].min());minimum.append(z)
        assert z>=-.001,('Ground crossing between keys',o.name,float(f),z)
        if f>=24:
            error=float(np.abs(a-final[o.name]).max());max_final_error=max(max_final_error,error)
            assert error<1e-6,('Harvest end changed',o.name,float(f),error)
            error=float(np.abs(normals(o,dg)-final_normals[o.name]).max());max_normal_error=max(max_normal_error,error)
            assert error<1e-5,('Final shading normals changed',o.name,float(f),error)
    rows.append({'pose':float(f),'minimum_ground_z_m':min(minimum)})
for stage in record['stages']:
    hinge=bpy.data.objects[stage+'_CUT_HINGE'];angles=[]
    for f in (18,21,24):bpy.context.scene.frame_set(f);angles.append(math.degrees(hinge.rotation_axis_angle[0]))
    assert angles[0]>angles[1]+2 and abs(angles[2]-82)<.01,(stage,'Rebound not present',angles)
report={'pass':True,'scene_sha256':record['scene_sha256'],'base_scene_sha256':record['spring_r3']['base_scene_sha256'],'provenance':provenance,'intermediate_poses_checked':len(rows),'minimum_ground_z_m':min(r['minimum_ground_z_m'] for r in rows),'maximum_unrelated_evaluated_error_m':max(errors),'maximum_final_evaluated_error_m':max_final_error,'maximum_final_corner_normal_error':max_normal_error,'appearance_unchanged':True,'records':rows,'note':'Contact geometry and preservation checks, not physical species calibration or author visual approval.'}
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('OAK_SPRING_CHECKS_OK',len(rows),report['minimum_ground_z_m'],max_final_error,flush=True)
