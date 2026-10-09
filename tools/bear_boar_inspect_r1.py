"""Original native bear/boar inventory; no retarget or pose edits.

Boar is PRIVATE PERSONAL REVIEW ONLY, not CC-BY release-cleared.
"""
from pathlib import Path
import bpy,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/bear_boar_r1';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
boar=json.loads((ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json').read_text(encoding='utf-8'))
assert boar['permitted_intended_use'].startswith('Local personal') and 'UNRESOLVED' not in boar['status'] and boar['release_block']
files=[Path(__file__)]+list((ROOT/'assets_src/bear_wildmesh_r1').iterdir())+list((ROOT/'assets_src/boar_personal_review_r1').iterdir())
gate=check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
def signature():
 d={'meshes':{m.name:{'v':[list(v.co) for v in m.data.vertices],'p':[list(p.vertices) for p in m.data.polygons],'w':[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices],'uv':[[list(v.uv) for v in l.data] for l in m.data.uv_layers],'groups':list(m.vertex_groups.keys())} for m in bpy.data.objects if m.type=='MESH'},'bones':{o.name:[(b.name,b.parent.name if b.parent else None,[list(v) for v in b.matrix_local]) for b in o.data.bones] for o in bpy.data.objects if o.type=='ARMATURE'}}
 return hashlib.sha256(json.dumps(d,separators=(',',':')).encode()).hexdigest()
result={'status':'Original local source inventory; boar personal preview only; no release/install','provenance':gate,'animals':{}}
for name,src in [('bear','assets_src/bear_wildmesh_r1/Bear Animated.fbx'),('boar','assets_src/boar_personal_review_r1/Boar.fbx')]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(ROOT/src),use_anim=True)
 rigs=[o for o in bpy.data.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.data.objects if o.type=='MESH']
 for r in rigs:
  if r.animation_data:r.animation_data.action=None;r.animation_data.use_nla=False
  r.data.pose_position='REST'
 bpy.context.view_layer.update()
 actions=[{'name':a.name,'range':list(a.frame_range),'slots':[s.identifier for s in a.slots]} for a in bpy.data.actions]
 for a in bpy.data.actions:a.use_fake_user=True
 path=OUT/(name+'_source_r1.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
 result['animals'][name]={'source':src,'signature':signature(),'scene':path.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actions':actions,'rigs':[{'name':r.name,'matrix':[list(v) for v in r.matrix_world],'bones':[(b.name,b.parent.name if b.parent else None,list(r.matrix_world@b.head_local),list(r.matrix_world@b.tail_local)) for b in r.data.bones]} for r in rigs],'meshes':[{'name':m.name,'vertices':len(m.data.vertices),'materials':[a.name for a in m.data.materials],'bounds':{'min':[min((m.matrix_world@v.co)[i] for v in m.data.vertices) for i in range(3)],'max':[max((m.matrix_world@v.co)[i] for v in m.data.vertices) for i in range(3)]}} for m in meshes],'images':[{'name':i.name,'filepath':i.filepath,'size':list(i.size)} for i in bpy.data.images]}
 print('NATIVE_ANIMAL_INVENTORY',name,json.dumps(actions),flush=True)
(OUT/'source_inventory_r1.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
