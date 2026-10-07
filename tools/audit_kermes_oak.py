"""Headless source inspection; preserves the six verified source files."""
from pathlib import Path
import sys,json,hashlib
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
source=ROOT/'assets_src/animated_oak_trees'; out=ROOT/'work/kermes_oak_r1'; out.mkdir(parents=True,exist_ok=True)
inputs={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source.rglob('*') if p.is_file()}
gate=check({'input_sha256':inputs})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source/'source/AnimatedOak.glb'))
sc=bpy.context.scene; sc.frame_set(1)
objects=[]
for o in bpy.data.objects:
    if o.type not in ('MESH','ARMATURE'):continue
    entry={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None}
    if o.type=='MESH':
        points=[o.matrix_world@Vector(p) for p in o.bound_box]
        entry.update(vertices=len(o.data.vertices),faces=len(o.data.polygons),materials=[m.name for m in o.data.materials],
                     minimum=[min(p[i] for p in points) for i in range(3)],maximum=[max(p[i] for p in points) for i in range(3)])
    else:entry['bones']=len(o.data.bones)
    objects.append(entry)
actions=[{'name:a':a.name,'range':list(a.frame_range),'slots':len(a.slots)} for a in bpy.data.actions]
report={'input_sha256':inputs,'provenance':gate,'objects':objects,'actions':actions,
        'materials':[{'name':m.name,'nodes':[(n.name,n.type,getattr(getattr(n,'image',None),'name',None)) for n in m.node_tree.nodes]} for m in bpy.data.materials if m.use_nodes]}
(out/'source_audit.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'source_inspection.blend'),compress=True)
print('OAK_AUDIT',json.dumps(report['objects']),json.dumps(actions),flush=True)
