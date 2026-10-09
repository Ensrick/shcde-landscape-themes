"""Measure complete rest-cycle endpoint joins on all visible meshes in saved scenes."""
from pathlib import Path
import bpy,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
records=[]
for animal in ['bear','boar']:
 scene=ROOT/'work/bear_boar_r1'/(animal+'_rest_r1.blend');bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False);rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');root=bpy.data.objects['CONTACT_ROOT'];meshes=[o for o in bpy.data.objects if o.type=='MESH'];points={}
 for clip in ['LieDown','LyingIdle','Rise']:
  for o,name in [(rig,'NATIVE_'),(root,'GROUND_')]:
   a=bpy.data.actions[name+clip];o.animation_data.action=a;o.animation_data.action_slot=a.slots[0]
  for label,f in [('start',round(bpy.data.actions['NATIVE_'+clip].frame_range[0])),('end',round(bpy.data.actions['NATIVE_'+clip].frame_range[1]))]:
   bpy.context.scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rows=[]
   for o in meshes:
    ev=o.evaluated_get(dg);rows.extend(ev.matrix_world@v.co for v in ev.data.vertices)
   points[(clip,label)]=rows
 joins={name:max((a-b).length for a,b in zip(points[x],points[y])) for name,x,y in [('down_rest',('LieDown','end'),('LyingIdle','start')),('rest_loop',('LyingIdle','end'),('LyingIdle','start')),('rest_rise',('LyingIdle','end'),('Rise','start')),('cycle_wrap',('Rise','end'),('LieDown','start'))]}
 records.append({'animal':animal,'scene_sha256':sha(scene),'all_visible_mesh_joins_max_m':joins,'status':'Measured native-source joins; author verdict pending, no waiver/blend applied'})
 print('NATIVE_CYCLE_JOINS',animal,joins,flush=True)
(ROOT/'work/bear_boar_r1/cycle_joins_r1.json').write_bytes((json.dumps({'provenance':gate,'animals':records},indent=2)+'\n').encode())
