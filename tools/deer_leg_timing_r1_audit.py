"""Independent saved-scene audit for candidate forelegs; never modifies source scenes."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
out=ROOT/'work/deer_leg_timing_r1/saved_audit.json';assert not out.exists();reports=[]
for kind,scene,prefix,gprefix in [('before',ROOT/'work/deer_demo_fit_r1/deer_fit_r1.blend','QT_TRANSFER_','GROUND_'),('candidate',ROOT/'work/deer_leg_timing_r1/candidate/deer_foreleg_stable_r1.blend','FORELEG_STABLE_','FORELEG_GROUND_')]:
 bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False);sc=bpy.context.scene;t=bpy.data.objects['RealisticDeer_TARGET'];r=bpy.data.objects['CONTACT_ROOT'];m=bpy.data.objects['RealisticDeer_BODY']
 restxyz=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);edges=np.array([tuple(e.vertices) for e in m.data.edges]);lengths=np.linalg.norm(restxyz[edges[:,1]]-restxyz[edges[:,0]],axis=1);valid=lengths>.005;edges=edges[valid];lengths=lengths[valid]
 for clip in ('Idle','Walk'):
  a=bpy.data.actions[prefix+clip];assign(t,a);assign(r,bpy.data.actions[gprefix+clip]);first,last=map(float,a.frame_range);maxsteps={};lastq={};xyzrows=[];floor=100;p95=0;maxstretch=0;scales=0
  for j in range(round((last-first)*8)+1):
   f=first+j*.125;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   points={side:{n:list(t.matrix_world@t.pose.bones[f'LegF{side}'+n].head) for n in ('1','2','3','Ankle')} for side in ('L','R')};xyzrows.append({'frame':f,'joints':points,'root_z':r.location.z})
   for p in t.pose.bones:
    scales=max(scales,max(abs(v-1) for v in p.scale))
    if p.name.startswith(('LegFL','LegFR')) and ('Digit' not in p.name):
     q=(t.matrix_world@p.matrix).to_quaternion()
     if p.name in lastq:maxsteps[p.name]=max(maxsteps.get(p.name,0),math.degrees(q.rotation_difference(lastq[p.name]).angle))
     lastq[p.name]=q.copy()
   # Audit skin at every original/dense bake key, and skeleton between them.
   if j%2==0:
    ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices]);assert np.isfinite(xyz).all();floor=min(floor,float(xyz[:,2].min()));stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/lengths;p95=max(p95,float(np.percentile(stretch,95)));maxstretch=max(maxstretch,float(stretch.max()))
  speeds={}
  for side in ('L','R'):
   for joint in ('1','2','3','Ankle'):
    pairs=[{'frame':b['frame'],'z_speed':(b['joints'][side][joint][2]-old['joints'][side][joint][2])*240,'speed':sum(((b['joints'][side][joint][i]-old['joints'][side][joint][i])*240)**2 for i in range(3))**.5} for old,b in zip(xyzrows,xyzrows[1:])]
    speeds[side+joint]={'max_down':min(p['z_speed'] for p in pairs),'max_speed':max(p['speed'] for p in pairs)}
  reports.append({'version':kind,'clip':clip,'scene_sha256':sha(scene),'skeleton_samples':len(xyzrows),'geometry_samples':(len(xyzrows)+1)//2,'max_world_rotation_step_deg_per_eighth_frame':maxsteps,'minimum_skin_height_m':floor,'edge_stretch_p95':p95,'edge_stretch_max':maxstretch,'unit_scale_error':scales,'speeds':speeds})
  print('SAVED_FORELEG_AUDIT',kind,clip,'p95',p95,'worst',maxstretch,'floor',floor,'rotation',maxsteps,flush=True)
  if kind=='candidate':assert floor>=-.001 and p95<1.5 and scales<.001
out.write_bytes((json.dumps({'status':'numeric checks only; author motion review required','provenance':gate,'reports':reports},indent=2)+'\n').encode())
