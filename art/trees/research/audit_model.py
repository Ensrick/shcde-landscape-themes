"""Read-only Blender asset inspection. Never saves or edits the source file.

blender --background --disable-autoexec -t 2 --python audit_model.py -- SOURCE OUTPUT
Only FBX and BLEND are accepted. JSON contains measurements, not model data.
"""
import bpy
import hashlib
import json
import sys
from pathlib import Path
from mathutils import Vector

source, output = map(Path, sys.argv[sys.argv.index('--') + 1:])
if source.suffix.lower() == '.blend':
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
elif source.suffix.lower() == '.fbx':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source), use_anim=True)
else:
    raise ValueError('Expected BLEND or FBX')

objects = []
for obj in bpy.data.objects:
    item = dict(name=obj.name, type=obj.type, parent=obj.parent.name if obj.parent else None,
                location=list(obj.location), dimensions=list(obj.dimensions), scale=list(obj.scale),
                modifiers=[dict(name=m.name, type=m.type) for m in obj.modifiers],
                action=obj.animation_data.action.name if obj.animation_data and obj.animation_data.action else None)
    if obj.type == 'MESH':
        coords = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        item.update(vertices=len(obj.data.vertices), polygons=len(obj.data.polygons),
                    material_slots=[s.material.name if s.material else None for s in obj.material_slots],
                    bounds_min=[min(v[i] for v in coords) for i in range(3)],
                    bounds_max=[max(v[i] for v in coords) for i in range(3)],
                    vertex_groups=[v.name for v in obj.vertex_groups],
                    shape_keys=[k.name for k in obj.data.shape_keys.key_blocks] if obj.data.shape_keys else [])
    objects.append(item)

images = []
for image in bpy.data.images:
    images.append(dict(name=image.name, path=image.filepath,
                       packed=bool(image.packed_file), size=list(image.size),
                       external_exists=Path(bpy.path.abspath(image.filepath)).is_file() if image.filepath else False))
materials = []
for mat in bpy.data.materials:
    nodes = []
    if mat.use_nodes:
        for node in mat.node_tree.nodes:
            entry = dict(name=node.name, type=node.type)
            if node.type == 'TEX_IMAGE':
                entry['image'] = node.image.name if node.image else None
            nodes.append(entry)
    materials.append(dict(name=mat.name, nodes=nodes))
report = dict(source_name=source.name, source_bytes=source.stat().st_size,
              source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              blender_version=bpy.app.version_string,
              units=dict(system=bpy.context.scene.unit_settings.system, scale_length=bpy.context.scene.unit_settings.scale_length),
              frame_range=[bpy.context.scene.frame_start, bpy.context.scene.frame_end],
              actions=[dict(name=a.name, frames=list(a.frame_range)) for a in bpy.data.actions],
              objects=objects, images=images, materials=materials)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2), encoding='utf-8')
print('AUDIT_WRITTEN', output)
