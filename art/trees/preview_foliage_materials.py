"""Small CPU-only material comparison. No geometry changes or installed art writes.
Run headless Blender with --python ... -- [--inspect]. Source scenes stay intact.
"""
from pathlib import Path
import argparse, hashlib, json, math, sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from foliage_materials import apply as apply_foliage_materials
p = argparse.ArgumentParser()
p.add_argument('--inspect', action='store_true')
p.add_argument('--tree', choices=('pine02', 'cypress01'))
p.add_argument('--pine-scales', action='store_true', help='Also render +20% and +30% pine size candidates, anchored at ground.')
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out = ROOT / 'review/foliage_r3'
out.mkdir(parents=True, exist_ok=True)
report_path = out / 'material_report.json'
reports = json.loads(report_path.read_text()) if report_path.exists() else {}
for tree in ((args.tree,) if args.tree else ('pine02', 'cypress01')):
    source = ROOT / f'candidates/forest_r2/{tree}/lifecycle.blend'
    manifest = json.loads(source.with_name('manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    materials = [m for m in bpy.data.materials if ('Leaf' in m.name or 'FOLIAGE' in m.name) and 'WITHERED' not in m.name and m.use_nodes]
    reports[tree] = {'source_sha256': manifest['scene_sha256'], 'materials': {}}
    for mat in materials:
        reports[tree]['materials'][mat.name] = [
            {'name': n.name, 'type': n.type, 'inputs': {s.name: (list(s.default_value) if hasattr(s.default_value, '__len__') else s.default_value)
                for s in n.inputs if hasattr(s, 'default_value') and not s.is_linked}}
            for n in mat.node_tree.nodes if n.type in ('BSDF_PRINCIPLED', 'HUE_SAT')]
    (out/'material_report.json').write_text(json.dumps(reports, indent=2))
    if args.inspect:
        continue
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            obj.hide_render = not (obj.get('growth_stage') == 'mature' and obj.get('tree_mode') == 'standing')
    scene.frame_set(13)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.render.resolution_x = 512
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.sensor_fit = 'HORIZONTAL'
    scene.camera.data.ortho_scale = 512 / (2048 / 45.25)
    scene.camera.rotation_euler = (math.radians(60), 0, math.radians(45))
    scene.camera.location = Vector((0, 0, 3.3)) + scene.camera.rotation_euler.to_quaternion() @ Vector((0, 0, 35))
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.use_nodes = False
    scene.render.filepath = str(out/f'{tree}_installed.png')
    bpy.ops.render.render(write_still=True)
    apply_foliage_materials(materials)
    scene.render.filepath = str(out/f'{tree}_candidate.png')
    bpy.ops.render.render(write_still=True)
    if args.pine_scales and tree.startswith('pine'):
        anchor = bpy.data.objects['mature_ROOT_GROUND']
        original_scale = anchor.scale.copy()
        for scale in (1.2, 1.3):
            anchor.scale = original_scale * scale
            bpy.context.view_layer.update()
            scene.render.filepath = str(out/f'{tree}_candidate_{round(scale*100)}.png')
            bpy.ops.render.render(write_still=True)
        anchor.scale = original_scale
    print('FOLIAGE_PREVIEW_DONE', tree, flush=True)
