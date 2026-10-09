"""Exact protected-source comparison and reopened quarter-frame rest checks."""
from pathlib import Path
import bpy,numpy as np,json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
def tracks(a):return digest([(fc.data_path,fc.array_index,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in fc.keyframe_points]) for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves])
def skin():
 t=bpy.data.objects['RealisticDeer_TARGET']
 meshes={o.name:{'v':[list(v.co) for v in o.data.vertices],'p':[list(p.vertices) for p in o.data.polygons],'uv':[[list(v.uv) for v in l.data] for l in o.data.uv_layers],'w':[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices],'groups':list(o.vertex_groups.keys()),'materials':[m.name for m in o.data.materials],'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'bone':o.parent_bone,'matrix_basis':[list(v) for v in o.matrix_basis],'parent_inverse':[list(v) for v in o.matrix_parent_inverse],'visible':not o.hide_render} for o in bpy.data.objects if o.type=='MESH'}
 bones=[(b.name,b.parent.name if b.parent else None,[list(v) for v in b.matrix_local],b.length) for b in t.data.bones]
 materials={m.name:[(n.name,n.bl_idname,[(i.name,list(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if hasattr(i,'default_value')],n.image.name if n.type=='TEX_IMAGE' and n.image else None) for n in m.node_tree.nodes] for m in bpy.data.materials if m.use_nodes}
 return digest({'meshes':meshes,'bones':bones,'materials':materials})
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
reports=[]
for animal,src in [('deer','work/deer_demo_fit_r1/deer_fit_r1.blend'),('stag','work/stag_corpse_r2/stag_corpse_r2.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/src),load_ui=False,use_scripts=False)
 preserved=skin();original={a.name:tracks(a) for a in bpy.data.actions};body=bpy.data.objects['RealisticDeer_BODY'];t=bpy.data.objects['RealisticDeer_TARGET']
 coords=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices]);edges=np.array([tuple(e.vertices) for e in body.data.edges]);lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
 candidate=ROOT/('work/'+animal+'_rest_r3/'+animal+'_rest_r3.blend');bpy.ops.wm.open_mainfile(filepath=str(candidate),load_ui=False,use_scripts=False)
 assert skin()==preserved,'Original mesh/rig/material/attachment changed'
 assert all(name in bpy.data.actions and tracks(bpy.data.actions[name])==sig for name,sig in original.items()),'Existing animation changed'
 t=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticDeer_BODY'];sc=bpy.context.scene
 surfaces=[body]+[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Deer_Antler')]
 clips=[];endpoints={}
 for clip in ['LieDown','LyingIdle','Rise']:
  a=bpy.data.actions['NATIVE_'+clip];action(t,a);action(root,bpy.data.actions['GROUND_'+clip]);samples=[]
  for j in range(int((a.frame_range[1]-1)*4)+1):
   f=1+j*.25;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   ev=body.evaluated_get(dg);xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert xyz.shape==(6616,3) and np.isfinite(xyz).all()
   minimum=float(xyz[:,2].min())
   for o in surfaces[1:]:
    ev=o.evaluated_get(dg);minimum=min(minimum,min((ev.matrix_world@v.co).z for v in ev.data.vertices))
   stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths;scale=max(max(abs(v-1) for v in p.scale) for p in t.pose.bones)
   samples.append({'frame':f,'min_visible_z':minimum,'edge_p95':float(np.percentile(stretch,95)),'edge_max':float(stretch.max()),'scale_error':scale})
   if j==0 or j==int((a.frame_range[1]-1)*4):endpoints[(clip,'start' if j==0 else 'end')]=xyz.copy()
  clips.append({'clip':clip,'samples':samples,'floor_status':'PASS' if min(r['min_visible_z'] for r in samples)>=-.00401 else 'FAILED','scale_status':'PASS' if max(r['scale_error'] for r in samples)<.001 else 'FAILED','widespread_stretch_status':'PASS' if max(r['edge_p95'] for r in samples)<1.5 else 'FAILED'})
 joins={name:float(np.max(np.linalg.norm(endpoints[x]-endpoints[y],axis=1))) for name,x,y in [('rest_loop',('LyingIdle','start'),('LyingIdle','end')),('down_rest',('LieDown','end'),('LyingIdle','start')),('rest_rise',('LyingIdle','end'),('Rise','start')),('standing',('LieDown','start'),('Rise','end'))]}
 ok=all(c[k]=='PASS' for c in clips for k in ['floor_status','scale_status','widespread_stretch_status']) and max(joins.values())<.003
 report={'animal':animal,'status':'PASS_SAMPLED; anatomy/visual/author acceptance pending' if ok else 'FAILED; do not promote','source':src,'source_sha256':hashlib.sha256((ROOT/src).read_bytes()).hexdigest(),'scene':candidate.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'original_actions_checked':len(original),'protected_scene_signature':preserved,'joins_max_vertex_error_m':joins,'actions':clips,'scope':'Exact source skin/rest/material/attachment/all-action preservation; quarter-frame visible-body/rack floor, unit scale, p95 edge stretch and whole-body endpoints. Not full self-collision or veterinary ROM validation. Local maximum skin stretch retained as a review limitation.','provenance':gate}
 (candidate.parent/'rest_audit_r3.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');reports.append(report)
 print('CERVID_REST_AUDIT',animal,report['status'],joins,[(c['clip'],min(s['min_visible_z'] for s in c['samples'])) for c in clips],flush=True)
(ROOT/'work/deer_rest_r3/audit_summary_r3.json').write_text(json.dumps({'status':'PASS_SAMPLED' if all(r['status'].startswith('PASS') for r in reports) else 'FAILED','animals':[{k:v for k,v in r.items() if k!='actions'} for r in reports]},indent=2)+'\n',encoding='utf-8')
assert all(r['status'].startswith('PASS') for r in reports),'Retain failed evidence; candidate not ready'
