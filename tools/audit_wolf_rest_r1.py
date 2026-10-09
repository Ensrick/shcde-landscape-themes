"""Reopen wolf rest candidate: baseline preservation and quarter-frame geometry.

These checks diagnose support, paws and head height; they do not approve anatomy.
"""
from pathlib import Path
import bpy,json,hashlib,sys,argparse
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--scene',required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);candidate=ROOT/args.scene;baseline=ROOT/'work/wolf_native_r8/wolf_native_r8.blend'
files=[Path(__file__),ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx'];gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='491f8e137b0405fce748932e5f459b675927ee035a9916643a0603e6bec453ad'
def sig(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def curves(a):return sig([(fc.data_path,fc.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in fc.keyframe_points]) for l in a.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves])
def skin(m):return sig({'v':[list(v.co) for v in m.data.vertices],'p':[list(p.vertices) for p in m.data.polygons],'uv':[list(v.uv) for l in m.data.uv_layers for v in l.data],'w':[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices],'groups':list(m.vertex_groups.keys()),'slots':[m.name for m in m.data.materials],'faceslots':[p.material_index for p in m.data.polygons]})
def rest(t):return sig([(b.name,b.parent.name if b.parent else None,[list(x) for x in b.matrix_local],b.length) for b in t.data.bones])
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def measure(t,m,root,clip):
 action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);sc=bpy.context.scene;sc.frame_set(1);bpy.context.view_layer.update();ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);g={m.vertex_groups[n].index for n in ('Pelvis','Spine1','Spine2','Chest')};ids=[v.index for v in m.data.vertices if sum(x.weight for x in v.groups if x.group in g)>.8];return {'body_min_z':float(xyz[ids,2].min()),'floor_min_z':float(xyz[:,2].min()),'head_z':float((t.matrix_world@t.pose.bones['Head'].head).z)}
bpy.ops.wm.open_mainfile(filepath=str(baseline),load_ui=False,use_scripts=False);t=bpy.data.objects['RealisticWolf_TARGET'];m=bpy.data.objects['RealisticWolf_MESH'];root=bpy.data.objects['CONTACT_ROOT'];expected={'skin':skin(m),'rest':rest(t),'actions':{a.name:curves(a) for a in bpy.data.actions},'props':{n:skin(bpy.data.objects[n]) for n in ('Chest_Arrow','Corpse_Pool')}};before=measure(t,m,root,'LyingIdle')
bpy.ops.wm.open_mainfile(filepath=str(candidate),load_ui=False,use_scripts=False);t=bpy.data.objects['RealisticWolf_TARGET'];m=bpy.data.objects['RealisticWolf_MESH'];root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene;t.data.pose_position='POSE'
assert skin(m)==expected['skin'] and rest(t)==expected['rest'];assert all(skin(bpy.data.objects[n])==v for n,v in expected['props'].items());assert not any(p.constraints for p in t.pose.bones)
allowed={pre+clip for pre in ('NATIVE_','GROUND_') for clip in ('LieDown','LyingIdle','Rise')};preserved={}
for name,h in expected['actions'].items():
 actual='REJECTED_R8_'+name if name in allowed else name;assert actual in bpy.data.actions and curves(bpy.data.actions[actual])==h,name;preserved[name]=actual
coords=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);edges=np.array([tuple(e.vertices) for e in m.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid];g={m.vertex_groups[n].index for n in ('Pelvis','Spine1','Spine2','Chest')};ids=[v.index for v in m.data.vertices if sum(x.weight for x in v.groups if x.group in g)>.8];assert len(ids)>100
records=[]
for clip in ('LieDown','LyingIdle','Rise'):
 a=bpy.data.actions['NATIVE_'+clip];action(t,a);action(root,bpy.data.actions['GROUND_'+clip]);rows=[]
 for i in range(round((a.frame_range[1]-a.frame_range[0])*4)+1):
  f=float(a.frame_range[0]+i*.25);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert xyz.shape==(8447,3) and np.isfinite(xyz).all();stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
  row={'frame':f,'min_z':float(xyz[:,2].min()),'body_min_z':float(xyz[ids,2].min()),'head_z':float((t.matrix_world@t.pose.bones['Head'].head).z),'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch.max()),'bone_scale_error':max(max(abs(x-1) for x in p.scale) for p in t.pose.bones),'paw_bones':{n:{'head':list(t.matrix_world@t.pose.bones[n].head),'tail':list(t.matrix_world@t.pose.bones[n].tail)} for n in ('LegFLAnkle','LegFRAnkle','LegBLAnkle','LegBRAnkle')}};rows.append(row)
 status='PASS_SAMPLED' if min(x['min_z'] for x in rows)>=-.00401 and max(x['edge_stretch_p95'] for x in rows)<1.5 and max(x['bone_scale_error'] for x in rows)<.001 else 'FAILED'
 records.append({'clip':clip,'status':status,'samples':rows});print('REST_REOPENED',clip,len(rows),status,'floor',min(x['min_z'] for x in rows),'body',min(x['body_min_z'] for x in rows),'head',min(x['head_z'] for x in rows),flush=True)
report={'status':'Source/action preservation verified; geometry diagnostic only; author approval pending','provenance':gate,'source_scene_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'scene_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'preserved_actions':preserved,'source_signatures':expected,'rejected_baseline_first_rest':before,'candidate_first_rest':measure(t,m,root,'LyingIdle'),'actions':records,'limits':'No canine clinical ROM, sole contact normals, all skin self-collision or author acceptance certified. Paw landmarks/support and full multi-angle motion must be reviewed.'}
(candidate.parent/'rest_audit_r1.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());assert all(r['status']=='PASS_SAMPLED' for r in records),'Preserved failed trial; no promotion'
