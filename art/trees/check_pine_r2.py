"""Reopen R1/R2, check preservation, roots, and actual saved fall transforms."""
from pathlib import Path
import hashlib,json
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'candidates/pine_r2'
def xyz(items):
    out=np.empty(len(items)*3,dtype=np.float32);items.foreach_get('co',out)
    return out.reshape(-1,3)
def digest_uv(mesh):
    h=hashlib.sha256()
    for layer in mesh.uv_layers:
        a=np.empty(len(layer.data)*2,dtype=np.float32);layer.data.foreach_get('uv',a);h.update(a.tobytes())
    return h.hexdigest()
def world_z(obj):
    a=xyz(obj.data.vertices);m=np.array(obj.matrix_world)
    return a@m[:3,:3].T+m[:3,3]
bpy.ops.wm.open_mainfile(filepath=str(HERE/'candidates/pine_r1/pine_growth_wind.blend'),load_ui=False,use_scripts=False)
old={o.name:(xyz(o.data.shape_keys.key_blocks['Basis'].data),xyz(o.data.shape_keys.key_blocks['WIND_EXCURSION'].data),len(o.data.polygons),digest_uv(o.data),[m.name for m in o.data.materials]) for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')}
bpy.ops.wm.open_mainfile(filepath=str(OUT/'pine_growth_wind_fall.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
result={'standing_preserved':[],'stages':{},'errors':[]}
for obj in bpy.data.objects:
    if obj.get('tree_mode')!='standing':continue
    a,b,n,uv,mats=old[obj.name];basis=xyz(obj.data.shape_keys.key_blocks['Basis'].data);key=xyz(obj.data.shape_keys.key_blocks['WIND_EXCURSION'].data)
    assert np.array_equal(a,basis),obj.name+' Basis changed'
    assert len(obj.data.polygons)==n and digest_uv(obj.data)==uv
    assert [m.name for m in obj.data.materials]==mats
    assert np.allclose(key,a+2.4*(b-a),atol=5e-7)
    result['standing_preserved'].append(obj.name)
for stage in ('sapling','young','medium','mature'):
    standing=[o for o in bpy.data.objects if o.get('growth_stage')==stage and o.get('tree_mode')=='standing']
    fall=[o for o in bpy.data.objects if o.get('growth_stage')==stage and o.get('tree_mode')=='fall']
    stump=bpy.data.objects[stage+'_STUMP'];stump_start=world_z(stump).copy()
    height=max(float(xyz(o.data.shape_keys.key_blocks['Basis'].data)[:,2].max()) for o in standing)
    sc.frame_set(1)
    maxroot=0.;minfall=[];maxstump=0.
    for frame in range(1,26):
        sc.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();dg.update()
        for obj in standing:
            base=xyz(obj.data.shape_keys.key_blocks['Basis'].data);mask=base[:,2]<=height*.1
            if not mask.any():continue
            evaluated=xyz(obj.evaluated_get(dg).data.vertices)
            maxroot=max(maxroot,float(np.max(np.linalg.norm(evaluated[mask]-base[mask],axis=1))))
        maxstump=max(maxstump,float(np.max(np.abs(world_z(stump)-stump_start))))
        if frame<=24:minfall.append(min(float(world_z(o)[:,2].min()) for o in fall))
    log_min={o.name:float(world_z(o)[:,2].min()) for o in bpy.data.objects if o.get('growth_stage')==stage and str(o.get('tree_mode','')).startswith('log')}
    assert maxroot<1e-6 and maxstump<1e-6
    assert min(minfall)>0 and min(log_min.values())>0
    # Cap separation at upright start: both surfaces share the same cut plane.
    sc.frame_set(1);bpy.context.view_layer.update()
    fallmin=min(float(world_z(o)[:,2].min()) for o in fall)
    stumpmax=float(world_z(stump)[:,2].max())
    assert abs(fallmin-stumpmax)<1e-5
    result['stages'][stage]={'standing_frames_checked':25,'fall_frames_checked':24,'root_max_drift_m':maxroot,'stump_max_drift_m':maxstump,'fall_min_world_z_m':minfall,'logs_min_world_z_m':log_min,'upright_cut_seam_gap_m':abs(fallmin-stumpmax)}
result['r2_scene_sha256']=hashlib.sha256((OUT/'pine_growth_wind_fall.blend').read_bytes()).hexdigest()
(OUT/'saved_scene_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('R2_CHECKS_PASS',len(result['standing_preserved']),'standing meshes; four ages; all poses',flush=True)
