"""Read-only rest/anatomy inventory of both preserved wolf sources."""
from pathlib import Path
import sys, json, hashlib
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
OUT=ROOT/'work/wolf_demo_fit_r1';OUT.mkdir(parents=True,exist_ok=True)
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__)]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
result={'provenance':gate,'sources':{}}
for name,path in [('demo',inputs[0]),('quaternius',inputs[2])]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=True)
    rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    for rig in rigs:
        if rig.animation_data:rig.animation_data.use_nla=False;rig.animation_data.action=None
        rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    points=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
    result['sources'][name]={'rigs':[{'name':r.name,'matrix_world':[list(row) for row in r.matrix_world],
        'bones':[{'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(r.matrix_world@b.head_local),'tail':list(r.matrix_world@b.tail_local),
                  'matrix_local':[list(row) for row in b.matrix_local],'deform':b.use_deform} for b in r.data.bones]} for r in rigs],
        'meshes':[{'name':m.name,'vertices':len(m.data.vertices),'faces':len(m.data.polygons),'groups':list(m.vertex_groups.keys()),'materials':[a.name for a in m.data.materials],
          'uv_layers':[a.name for a in m.data.uv_layers],'modifiers':[(a.name,a.type) for a in m.modifiers]} for m in meshes],
        'bounds':{'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]},
        'actions':[{'name':a.name,'range':list(a.frame_range),'slots':[s.identifier for s in a.slots]} for a in bpy.data.actions],
        'images':[{'name':i.name,'filepath':i.filepath,'size':list(i.size)} for i in bpy.data.images],
        'materials':[{'name':m.name,'diffuse':list(m.diffuse_color),'nodes':[{'name':n.name,'type':n.type,'inputs':{s.name:list(s.default_value) if hasattr(s.default_value,'__len__') else s.default_value for s in n.inputs if hasattr(s,'default_value') and s.name in ('Base Color','Alpha','Metallic','Roughness')}} for n in m.node_tree.nodes]} for m in bpy.data.materials if m.use_nodes]}
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{name}_raw.blend'))
(OUT/'inventory.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('WOLF_REST_INVENTORY',json.dumps(result),flush=True)
