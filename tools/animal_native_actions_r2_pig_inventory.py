"""Read actual CC0 farm-pig source actions before proposing any boar retarget."""
from pathlib import Path
import bpy,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[Path(__file__)]+list((ROOT/'assets_src/pig_quaternius_r1').iterdir());gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}})
out=ROOT/'work/animal_native_actions_r2/pig_inventory';out.mkdir(parents=True,exist_ok=True);rows=[]
for filename in ['Pig.fbx','Pig.blend']:
 source=ROOT/'assets_src/pig_quaternius_r1'/filename
 if source.suffix=='.fbx':
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True,automatic_bone_orientation=False)
 else:bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 record={'source':source.relative_to(ROOT).as_posix(),'sha256':sha(source),'fps':bpy.context.scene.render.fps/bpy.context.scene.render.fps_base,'actions':[{'name':a.name,'range':list(a.frame_range)} for a in bpy.data.actions],'rigs':[{'name':o.name,'bones':[{'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(b.head_local),'tail':list(b.tail_local)} for b in o.data.bones]} for o in bpy.data.objects if o.type=='ARMATURE'],'meshes':[{'name':o.name,'vertices':len(o.data.vertices),'weights':list(o.vertex_groups.keys())} for o in bpy.data.objects if o.type=='MESH'],'images':[{'name':i.name,'path':i.filepath} for i in bpy.data.images]}
 rows.append(record);print('ACTUAL_FARM_PIG_ACTIONS',filename,record['actions'],flush=True)
 if filename=='Pig.fbx':
  for a in bpy.data.actions:a.use_fake_user=True
  path=out/'pig_original_import.blend';assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path));record['private_scene_sha256']=sha(path)
(out/'inventory.json').write_bytes((json.dumps({'provenance':gate,'sources':rows,'status':'Read-only source inventory; no boar mapping or motion acceptance'},indent=2)+'\n').encode())
