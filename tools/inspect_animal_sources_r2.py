"""Read-only semantic rig, texture and actual action inventory; preserved imports."""
from pathlib import Path
import sys,json,hashlib
import bpy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/animal_sources_r2';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
inputs=[Path(__file__),ROOT/'assets_src/deer_demo_r1/DEER_DEMO.fbx',ROOT/'assets_src/deer_demo_r1/T_Deer.png',ROOT/'assets_src/deer_demo_r1/T_Antler.png',ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx',ROOT/'assets_src/animals_quaternius/Deer.fbx',ROOT/'assets_src/animals_quaternius/Stag.fbx']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
result={'provenance':gate,'sources':{}}
for name,path in [('deer_demo',inputs[1]),('bear',inputs[4]),('qt_deer',inputs[5]),('qt_stag',inputs[6])]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(path),use_anim=True)
 rigs=[o for o in bpy.data.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.data.objects if o.type=='MESH']
 for r in rigs:
  if r.animation_data:r.animation_data.action=None;r.animation_data.use_nla=False
  r.data.pose_position='REST'
 bpy.context.view_layer.update()
 result['sources'][name]={'rigs':[{'name':r.name,'matrix_world':[list(row) for row in r.matrix_world],
  'bones':[{'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(r.matrix_world@b.head_local),'tail':list(r.matrix_world@b.tail_local),'matrix_local':[list(row) for row in b.matrix_local]} for b in r.data.bones]} for r in rigs],
  'meshes':[{'name':m.name,'vertices':len(m.data.vertices),'faces':len(m.data.polygons),'groups':list(m.vertex_groups.keys()),'materials':[a.name for a in m.data.materials],'uv_layers':[a.name for a in m.data.uv_layers],
  'bounds':{'min':[min((m.matrix_world@v.co)[i] for v in m.data.vertices) for i in range(3)],'max':[max((m.matrix_world@v.co)[i] for v in m.data.vertices) for i in range(3)]}} for m in meshes],
  'actions':[{'name':a.name,'range':list(a.frame_range),'slots':[s.identifier for s in a.slots]} for a in bpy.data.actions],
  'images':[{'name':i.name,'filepath':i.filepath,'size':list(i.size)} for i in bpy.data.images]}
 for a in bpy.data.actions:a.use_fake_user=True
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'_raw.blend')))
 print('SOURCE_INVENTORY',name,json.dumps({'meshes':result['sources'][name]['meshes'],'actions':result['sources'][name]['actions']}) ,flush=True)
(OUT/'inventory.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
