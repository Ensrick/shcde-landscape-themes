"""Reopen exact animal trials, preserve sources and identify actual bad regions.

Original native clips are measured separately; skin maxima are diagnostics,
not a claim that every face passes. Floor failures remain explicit failures.
"""
from pathlib import Path
import bpy,numpy as np,json,sys,hashlib,argparse,math
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--animal',required=True,choices=['wolf','deer','stag']);p.add_argument('--scene',required=True);p.add_argument('--clips',nargs='+');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
wolf=args.animal=='wolf';path=ROOT/args.scene
files=[Path(__file__),ROOT/('assets_src/wolf_demo_r1/WOLF_DEMO.fbx' if wolf else 'assets_src/deer_demo_r1/DEER_DEMO.fbx')]
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
def skin(m):
 return hashlib.sha256(json.dumps({'v':[list(v.co) for v in m.data.vertices],'p':[list(p.vertices) for p in m.data.polygons],'uv':[list(v.uv) for l in m.data.uv_layers for v in l.data],'w':[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices],'groups':list(m.vertex_groups.keys())},separators=(',',':')).encode()).hexdigest()
def rest(r):return hashlib.sha256(json.dumps([(b.name,b.parent.name if b.parent else None,[list(row) for row in b.matrix_local]) for b in r.data.bones],separators=(',',':')).encode()).hexdigest()
def curves(a):return hashlib.sha256(json.dumps([(fc.data_path,fc.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in fc.keyframe_points]) for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves],separators=(',',':')).encode()).hexdigest()
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
raw=ROOT/('work/wolf_demo_fit_r1/demo_raw.blend' if wolf else 'work/animal_sources_r2/deer_demo_raw.blend')
bpy.ops.wm.open_mainfile(filepath=str(raw),load_ui=False,use_scripts=False);rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');mesh=next(o for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups)
rig.data.pose_position='POSE'
expected={'skin':skin(mesh),'rest':rest(rig),'native_actions':{a.name:curves(a) for a in bpy.data.actions}}
coords=np.array([tuple(mesh.matrix_world@v.co) for v in mesh.data.vertices]);edges=np.array([tuple(e.vertices) for e in mesh.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
native=[]
for a in bpy.data.actions:
 action(rig,a);values=[]
 for i in range(17):
  f=float(a.frame_range[0])+(a.frame_range[1]-a.frame_range[0])*i/16;bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths
  values.append({'frame':f,'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch.max()),'min_z':float(xyz[:,2].min())})
 native.append({'clip':a.name,'samples':values})
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False);rig=bpy.data.objects['RealisticWolf_TARGET' if wolf else 'RealisticDeer_TARGET'];mesh=bpy.data.objects['RealisticWolf_MESH' if wolf else 'RealisticDeer_BODY'];root=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene
assert skin(mesh)==expected['skin'] and rest(rig)==expected['rest'],'Preserved anatomy/skin changed'
assert all(n in bpy.data.actions and curves(bpy.data.actions[n])==h for n,h in expected['native_actions'].items()),'Original demo keys changed'
groups=list(mesh.vertex_groups.keys())
def weights(i):return sorted([(groups[g.group],g.weight) for g in mesh.data.vertices[i].groups],key=lambda r:r[1],reverse=True)[:4]
records=[]
actions=[a for a in bpy.data.actions if a.name.startswith(('NATIVE_','QT_TRANSFER_')) and (not args.clips or a.name.split('_',1)[-1] in args.clips or a.name in args.clips)]
for a in actions:
 prefix='NATIVE_' if a.name.startswith('NATIVE_') else 'QT_TRANSFER_';clip=a.name.removeprefix(prefix);action(rig,a);action(root,bpy.data.actions['GROUND_'+clip]);samples=[];worststretch=None;lowest=None
 for j in range(int((a.frame_range[1]-a.frame_range[0])*2)+1):
  f=float(a.frame_range[0])+j*.5;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert xyz.shape==(len(mesh.data.vertices),3) and np.isfinite(xyz).all()
  stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths;idx=int(stretch.argmax());low=int(xyz[:,2].argmin());scale_error=max(max(abs(v-1) for v in p.scale) for p in rig.pose.bones)
  row={'frame':f,'min_z':float(xyz[low,2]),'edge_stretch_p95':float(np.percentile(stretch,95)),'edge_stretch_max':float(stretch[idx]),'bone_scale_error':scale_error};samples.append(row)
  if worststretch is None or row['edge_stretch_max']>worststretch['ratio']:
   ids=edges[idx].tolist();worststretch={'frame':f,'ratio':row['edge_stretch_max'],'rest_length_m':float(lengths[idx]),'vertices':ids,'weights':[weights(i) for i in ids],'xyz':[xyz[i].tolist() for i in ids]}
  if lowest is None or row['min_z']<lowest['min_z']:lowest={'frame':f,'min_z':row['min_z'],'vertex':low,'weights':weights(low),'xyz':xyz[low].tolist()}
 record={'action':a.name,'frames':list(a.frame_range),'samples':samples,'lowest_region':lowest,'worst_edge':worststretch,
  'floor_status':'PASS_SAMPLED' if lowest['min_z']>=-.00401 else 'FAILED','scale_status':'PASS' if max(s['bone_scale_error'] for s in samples)<.001 else 'FAILED'}
 records.append(record);print('FIT_AUDIT',args.animal,a.name,'floor',record['floor_status'],'worst',json.dumps(worststretch),'low',json.dumps(lowest),flush=True)
report={'status':'Source preservation verified; sampled geometry diagnostic, not approval','provenance':gate,'animal':args.animal,'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_preservation':expected,'native_clip_reference':native,'actions':records,'edge_subset_min_rest_length_m':.005,'note':'Localized stretch, paw reach/sliding and antler/arrow floor clearance require visual review; no whole-mesh certification'}
(path.parent/(path.stem+'_audit_r3.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode())
