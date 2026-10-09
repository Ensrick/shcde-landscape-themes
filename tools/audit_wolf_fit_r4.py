"""Reopen the saved scene; verify preserved anatomy/skin and actual playback."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/wolf_demo_fit_r1'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__)]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
def signature(mesh,rig):
    return {'geometry':hashlib.sha256(json.dumps({'verts':[list(v.co) for v in mesh.data.vertices],'faces':[list(p.vertices) for p in mesh.data.polygons],'uv':[list(v.uv) for l in mesh.data.uv_layers for v in l.data],'weights':[[(g.group,g.weight) for g in v.groups] for v in mesh.data.vertices]},separators=(',',':')).encode()).hexdigest(),
        'rest':hashlib.sha256(json.dumps([(b.name,b.parent.name if b.parent else None,[list(row) for row in b.matrix_local]) for b in rig.data.bones],separators=(',',':')).encode()).hexdigest(),
        'vertex_groups':list(mesh.vertex_groups.keys()),'materials':[m.name for m in mesh.data.materials]}
def motion_hash(action):
    return hashlib.sha256(json.dumps([(fc.data_path,fc.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in fc.keyframe_points]) for l in action.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves],separators=(',',':')).encode()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(OUT/'demo_raw.blend'),load_ui=False,use_scripts=False)
rawrig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rawmesh=next(o for o in bpy.data.objects if o.type=='MESH');expected=signature(rawmesh,rawrig)
original_actions={a.name:motion_hash(a) for a in bpy.data.actions}
coords=np.array([tuple(rawmesh.matrix_world@v.co) for v in rawmesh.data.vertices]);edges=np.array([tuple(e.vertices) for e in rawmesh.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005
edges=edges[valid];lengths=lengths[valid]
bpy.ops.wm.open_mainfile(filepath=str(OUT/'wolf_retarget_r4.blend'),load_ui=False,use_scripts=False)
rig=bpy.data.objects['RealisticWolf_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH'];root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene
actual=signature(mesh,rig);assert expected==actual,'Original skin/anatomy changed'
assert all(a in bpy.data.actions and motion_hash(bpy.data.actions[a])==h for a,h in original_actions.items()),'Demo original animation keys changed'
rows=[]
for action in bpy.data.actions:
    if not action.name.startswith('QT_TRANSFER_'):continue
    clip=action.name.removeprefix('QT_TRANSFER_');rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0];root.animation_data.action=bpy.data.actions['GROUND_'+clip]
    for j in range(int((action.frame_range[1]-action.frame_range[0])*2)+1):
        f=float(action.frame_range[0])+j*.5;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());assert len(ev.data.vertices)==8447 and len(ev.data.polygons)==16262
        xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert np.isfinite(xyz).all()
        z=float(xyz[:,2].min());assert z>=-.00401,(clip,f,'floor penetration',z)
        stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
        p95=float(np.percentile(stretch,95));maximum=float(stretch.max())
        assert p95<1.5,(clip,f,'widespread stretch',p95)
        scale_error=max(max(abs(c-1) for c in p.scale) for p in rig.pose.bones)
        assert scale_error<.001,(clip,f,'bone scaling',scale_error)
        rows.append({'clip':clip,'frame':f,'min_z':z,'edge_stretch_p95':p95,'edge_stretch_max':maximum,'bone_scale_error':scale_error})
    print('REOPEN_AUDIT',clip,len([q for q in rows if q['clip']==clip]),flush=True)
record={'status':'PROPOSED: preservation and sampled playback checks; visual/author approval required','provenance':gate,
        'mesh_rig_preservation':actual,'original_demo_actions_unchanged':original_actions,
        'edge_subset':{'rest_world_length_min_m':.005,'count':len(edges),'p95_limit':1.5,'maximum_diagnostic_only':True},
        'samples':rows,'scene_sha256':hashlib.sha256((OUT/'wolf_retarget_r4.blend').read_bytes()).hexdigest()}
(OUT/'audit_r4.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
