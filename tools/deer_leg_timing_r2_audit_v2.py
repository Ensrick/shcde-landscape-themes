"""Reopen all saved cervid actions; compare real foreleg motion and skinned floor.

Numerical checks are regression checks, not an author's motion approval.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math,argparse
import numpy as np
from mathutils import Quaternion
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
p=argparse.ArgumentParser();p.add_argument('--animal',choices=['deer','stag'],required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);animal=args.animal
base=ROOT/'work/deer_leg_timing_r2'/animal/'candidate_v3';manifest=json.loads((base/'all_clips.json').read_bytes());dest=base/'saved_audit.json';assert not dest.exists()
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
def curves(a):return [f for l in a.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
def sig(a):return hashlib.sha256(json.dumps([(f.data_path,f.array_index,[(list(k.co),k.interpolation,list(k.handle_left),list(k.handle_right)) for k in f.keyframe_points]) for f in curves(a)],separators=(',',':')).encode()).hexdigest()
angle=lambda a,b:math.degrees(2*math.acos(min(1,abs(a.normalized().dot(b.normalized())))))
assert angle(Quaternion((1,0,0,0)),Quaternion((-1,0,0,0)))==0
assert angle(Quaternion((1,0,0,0)),Quaternion((0,1,0,0)))==180
reports=[];protected=[]
for version,path in [('baseline',f'work/animal_death_effects_r1/{animal}_death_effects_r1.blend'),('candidate',manifest['scene'])]:
 src=ROOT/path;bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 t=bpy.data.objects['RealisticDeer_TARGET'];r=bpy.data.objects['CONTACT_ROOT'];m=bpy.data.objects['RealisticDeer_BODY'];sc=bpy.context.scene
 protected.append(hashlib.sha256(json.dumps({'verts':[list(v.co) for v in m.data.vertices],'faces':[list(v.vertices) for v in m.data.polygons],'uv':[[list(v.uv) for v in l.data] for l in m.data.uv_layers],'weights':[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices],'rest':[(b.name,list(b.head_local),list(b.tail_local)) for b in t.data.bones]},separators=(',',':')).encode()).hexdigest())
 if version=='candidate':assert all(sig(bpy.data.actions[n])==h for n,h in manifest['preserved_actions'].items()),'Original curve changed'
 raw=np.array([tuple(v.co) for v in m.data.vertices]);edges=np.array([tuple(e.vertices) for e in m.data.edges]);lens=np.linalg.norm(raw[edges[:,0]]-raw[edges[:,1]],axis=1)*t.matrix_world.to_scale().x;valid=lens>.005;edges=edges[valid];lens=lens[valid]
 front={v.index for v in m.data.vertices if any(m.vertex_groups[g.group].name.startswith('LegF') and g.weight>.25 for g in v.groups)};frontmask=np.array([a in front and b in front for a,b in edges])
 for c in manifest['clips']:
  if c['clip']=='ArrowDeath':continue
  n=c['clip'];rest=c['rest_preserved'];action=c['action'] if version=='candidate' else ('NATIVE_' if rest else 'QT_TRANSFER_')+n;ground=c['ground'] if version=='candidate' else 'GROUND_'+n
  a=bpy.data.actions[action];assign(t,a);assign(r,bpy.data.actions[ground]);first,last=map(float,a.frame_range);prevq={};prevxyz={};steps={};maxdown={s:0 for s in ('L','R')};floor=100.;p95=0.;foremax=0.;maxscale=0.;rows=[];arrowmin=100.;lengtherror=0.
  for j in range(round((last-first)*8)+1):
   f=first+j*.125;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   for s in ('L','R'):
    p=t.matrix_world@t.pose.bones[f'LegF{s}Ankle'].head
    if s in prevxyz:maxdown[s]=min(maxdown[s],(p.z-prevxyz[s].z)*240)
    prevxyz[s]=p.copy()
    for part in ('1','2','3','Ankle'):
     name=f'LegF{s}{part}';bone=t.pose.bones[name];q=(t.matrix_world@bone.matrix).to_quaternion()
     if name in prevq:steps[name]=max(steps.get(name,0),angle(q,prevq[name]))
     prevq[name]=q.copy();maxscale=max(maxscale,max(abs(v-1) for v in bone.scale));lengtherror=max(lengtherror,abs((bone.tail-bone.head).length-bone.bone.length)*t.matrix_world.to_scale().x)
   if j%2==0:
    ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(ev.data.vertices)*3,dtype=np.float64);ev.data.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world);xyz=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];assert np.isfinite(xyz).all();floor=min(floor,float(xyz[:,2].min()));stretch=np.linalg.norm(xyz[edges[:,0]]-xyz[edges[:,1]],axis=1)/lens;p95=max(p95,float(np.percentile(stretch,95)));foremax=max(foremax,float(stretch[frontmask].max()))
    if c['blood']:
     ob=bpy.data.objects['DEFX_Arrow'].evaluated_get(bpy.context.evaluated_depsgraph_get());arrowmin=min(arrowmin,min((ob.matrix_world@v.co).z for v in ob.data.vertices))
  row={'version':version,'clip':n,'scene_sha256':sha(src),'frame_range':[first,last],'eighth_samples':round((last-first)*8)+1,'max_eighth_rotation_deg':steps,'max_downward_ankle_speed_m_s':maxdown,'skin_floor_m':floor,'edge_stretch_p95':p95,'foreleg_stretch_max':foremax,'scale_error':maxscale,'native_length_error_m':lengtherror,'arrow_floor_m':arrowmin if c['blood'] else None};reports.append(row)
  print('SAVED_CERVID_AUDIT',animal,version,n,'rotation',round(max(steps.values()),3),'down',maxdown,'floor',floor,'foreStretch',foremax,flush=True)
assert protected[0]==protected[1],'Mesh/UV/weights/rest altered'
comparisons=[];passed=True
for old,new in zip(reports[:10],reports[10:]):
 assert old['clip']==new['clip']
 n=new['clip'];rest=n in ('LieDown','LyingIdle','Rise')
 # Absolute floor/length checks, relative same-action continuity/stretch checks.
 checks={'range_preserved':old['frame_range']==new['frame_range'],'floor':new['skin_floor_m']>=-.001,'native_lengths':new['native_length_error_m']<.00005,'unit_scales':new['scale_error']<.001,'rotation_improved_or_preserved':max(new['max_eighth_rotation_deg'].values())<=max(old['max_eighth_rotation_deg'].values())+1e-3,'skin_stretch_not_regressed':new['foreleg_stretch_max']<=max(2.,old['foreleg_stretch_max'])*1.01,'arrow_floor':new['arrow_floor_m'] is None or new['arrow_floor_m']>=-.0041}
 if rest:checks['approved_motion_exact']=old['max_eighth_rotation_deg']==new['max_eighth_rotation_deg']
 passed &= all(checks.values());comparisons.append({'clip':n,'checks':checks})
dest.write_bytes((json.dumps({'animal':animal,'provenance':gate,'scene_sha256':manifest['scene_sha256'],'mesh_rest_signature':protected[0],'reports':reports,'comparisons':comparisons,'pass':bool(passed),'status':'Numerical regression only; complete visual and author review required'},indent=2)+'\n').encode())
assert passed,comparisons
