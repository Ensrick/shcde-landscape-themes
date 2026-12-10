"""Preserve R2; apply approved +30% pine size and reviewed leaf materials to all states."""
from pathlib import Path
import hashlib, json, sys
import bpy
from mathutils import Matrix
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from foliage_materials import apply, PRESET

trees = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['pine01', 'pine02', 'pine03', 'cypress01', 'cypress02', 'cypress03']
for tree in trees:
    source = HERE/f'candidates/forest_r2/{tree}'
    target = HERE/f'candidates/forest_r3/{tree}'
    manifest = json.loads((source/'manifest.json').read_text())
    assert hashlib.sha256((source/'lifecycle.blend').read_bytes()).hexdigest() == manifest['scene_sha256']
    if (target/'manifest.json').exists():
        old = json.loads((target/'manifest.json').read_text())
        assert old['prior_scene_sha256'] == manifest['scene_sha256']
        assert old['foliage_material_preset'] == PRESET
        assert hashlib.sha256((target/'lifecycle.blend').read_bytes()).hexdigest() == old['scene_sha256']
        print('FOREST_R3_REUSE', tree, flush=True)
        continue
    assert not (target/'lifecycle.blend').exists(), 'Unrecorded R3 scene; inspect before overwriting'
    target.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source/'lifecycle.blend'), load_ui=False, use_scripts=False)
    factor = 1.3 if tree.startswith('pine') else 1.
    seen = set()
    if factor != 1.:
        # Scale mesh coordinates AND every shape key, then local translations.
        # Keeping object scales at identity preserves the geometry checker's
        # reference coordinates, hinge physics and the fixed ground origins.
        for obj in bpy.data.objects:
            if obj.get('growth_stage') or obj.name.endswith(('_ROOT_GROUND', '_CUT_HINGE')):
                obj.location *= factor
                if obj.animation_data and obj.animation_data.action:
                    for curve in obj.animation_data.action.fcurves:
                        if curve.data_path == 'location':
                            for point in curve.keyframe_points:
                                point.co.y *= factor; point.handle_left.y *= factor; point.handle_right.y *= factor
                if obj.type == 'MESH' and obj.data.as_pointer() not in seen:
                    seen.add(obj.data.as_pointer())
                    obj.data.transform(Matrix.Scale(factor, 4), shape_keys=True)
                    obj.data.update()
        for stage in manifest['stages'].values():
            stage['height_m'] *= factor; stage['cut_m'] *= factor
            stage['hinge'] = [n*factor for n in stage['hinge']]
            for entry in stage['harvest']:
                if 'ground_min_z_m' in entry: entry['ground_min_z_m'] *= factor
        manifest['primary_peak_to_peak_metres'] = {k: v*factor for k, v in manifest['primary_peak_to_peak_metres'].items()}
    manifest['adjusted_leaf_materials'] = apply(bpy.data.materials)
    manifest['foliage_material_preset'] = PRESET
    manifest['uniform_size_factor_from_r2'] = factor
    manifest['pine_scale_approval'] = 'User approved 30% larger, 2026-10-03'
    manifest['status'] = 'R3: larger pines, brighter foliage; full lifecycle rerender required'
    bpy.context.scene.frame_set(13)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target/'lifecycle.blend'), compress=True)
    manifest['prior_scene_sha256'] = manifest['scene_sha256']
    manifest['scene_sha256'] = hashlib.sha256((target/'lifecycle.blend').read_bytes()).hexdigest()
    (target/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print('FOREST_R3_READY', tree, factor, manifest['stages']['mature']['height_m'], flush=True)
