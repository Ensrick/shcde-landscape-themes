"""Headless read-only Quaternius FBX intake: rigs, clips, materials and bounds."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
OUT=ROOT/'work/animals_r1';OUT.mkdir(parents=True,exist_ok=True)
sources={n:ROOT/f'assets_src/animals_quaternius/{n}.fbx' for n in ('Deer','Stag','Wolf')}
inputs={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources.values()}
gate=check({'input_sha256':inputs});result={'provenance_preflight':gate,'animals':{}}
for name,path in sources.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=True)
    rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    actions=[{'name':a.name,'start':float(a.frame_range[0]),'end':float(a.frame_range[1]),
              'slots':[s.identifier for s in a.slots]} for a in bpy.data.actions]
    box=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    bounds={'min':[min(v[i] for v in box) for i in range(3)],'max':[max(v[i] for v in box) for i in range(3)]}
    result['animals'][name]={'source_sha256':inputs[path.relative_to(ROOT).as_posix()],
        'fps':bpy.context.scene.render.fps,'rigs':[{'name':o.name,'bones':list(o.data.bones.keys()),
        'nla':[{'track':t.name,'strips':[{'name':s.name,'action':s.action.name if s.action else None} for s in t.strips]} for t in o.animation_data.nla_tracks]} for o in rigs],
        'meshes':[{'name':o.name,'vertices':len(o.data.vertices),'faces':len(o.data.polygons),
          'materials':[m.name if m else None for m in o.data.materials]} for o in meshes],
        'materials':[{'name':m.name,'diffuse':list(m.diffuse_color),'nodes':[{'name':n.name,'type':n.type} for n in m.node_tree.nodes] if m.use_nodes else []} for m in bpy.data.materials],
        'actions':actions,'bounds':bounds}
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{name.lower()}_source.blend'))
(OUT/'intake.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('ANIMAL_INTAKE',json.dumps({n:[a['name'] for a in d['actions']] for n,d in result['animals'].items()}),flush=True)
