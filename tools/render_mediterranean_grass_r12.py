"""Shared brighter sunlight; render every current ground family with its frozen layout."""
from pathlib import Path
import ast, hashlib, json, shutil

ROOT = Path(__file__).resolve().parents[1]
PRESET = ROOT / 'tools/mediterranean_terrain_lighting_r12.json'
lighting = json.loads(PRESET.read_text())
r8_source = ROOT / 'tools/render_mediterranean_grass_r8.py'
r11_source = ROOT / 'tools/render_mediterranean_grass_r11.py'
r11_manifest = ROOT / 'work/mediterranean_grass_r11/manifest.json'
r8_manifest = ROOT / 'work/mediterranean_grass_r8/manifest.json'
r11 = json.loads(r11_manifest.read_text())
r8 = json.loads(r8_manifest.read_text())
patch_code = next(ast.literal_eval(node.value) for node in ast.parse(r11_source.read_text()).body
                  if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'patch_code' for t in node.targets))

def render_field(field, baseline, keys):
    code = r8_source.read_text(encoding='utf-8')
    out_rel = f'work/mediterranean_grass_r12_{field}'

    def replace(old, new):
        nonlocal code
        assert code.count(old) == 1, (old, code.count(old))
        code = code.replace(old, new)

    replace('"\'work/mediterranean_grass_r8\'"', repr("'" + out_rel + "'"))
    replace("out = ROOT / 'work/mediterranean_grass_r8'", f"out = ROOT / '{out_rel}'")
    families = [(key, baseline['families'][key]['label'], baseline['families'][key]['field_root_count'] / 256.) for key in keys]
    replace("[('earth', 'Almost bare', .15), ('scrub', 'Thin', 32), ('thick_scrub', 'Medium', 81.828125), ('oasis', 'Thick', 204)]", repr(families))
    if field == 'clustered':
        replace("points = cache['points']", patch_code)
        replace("manifest['families']['earth']['field_visible_root_count'] = 10\nmanifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'", '')

    # Apply one common scene-light preset before rendering any family.
    anchor = "scope = {'__file__': str(reference), '__name__': 'r8_reference'}"
    setup = '''
light_anchor = "assert len(ground.data.vertices) == 4 and all(v.co.z == 0 for v in ground.data.vertices)"
assert code.count(light_anchor) == 1
light_setup = """
preset_path = ROOT / 'tools/mediterranean_terrain_lighting_r12.json'
shared_light = json.loads(preset_path.read_text())
sun = bpy.data.lights['sun']
sun.energy = shared_light['sun_energy']
sun.angle = math.radians(shared_light['sun_angle_degrees'])
bpy.data.objects['sun'].rotation_euler = tuple(math.radians(v) for v in shared_light['sun_rotation_degrees'])
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = tuple(shared_light['sky_rgb']) + (1.,)
bg.inputs[1].default_value = shared_light['sky_strength']
scene.view_settings.view_transform = shared_light['view_transform']
scene.view_settings.look = shared_light['view_look']
scene.view_settings.exposure = shared_light['exposure']
scene.view_settings.gamma = shared_light['gamma']
"""
code = code.replace(light_anchor, light_anchor + light_setup)
'''
    replace(anchor, setup + '\n' + anchor)
    scope = {'__file__': str(Path(__file__)), '__name__': f'r12_{field}'}
    exec(compile(code, str(r8_source), 'exec'), scope)
    out = ROOT / out_rel
    manifest = json.loads((out / 'manifest.json').read_text())
    for path in (r8_source, r11_source, PRESET, r11_manifest, r8_manifest):
        manifest['input_sha256'][str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest['lighting'] = lighting
    manifest['soil_settings_identical_to_r5'] = False
    manifest['soil_material_identical_to_r5'] = True
    manifest['lighting_only_change'] = 'sun energy5→8; other scene and shader settings retained'
    manifest['changes_from_r7']['retained'] = 'source-index dimensions, plant/soil shaders, original maps, camera, finishing; layout from R11 or R8 by family'
    manifest['changes_from_r7']['changes'] = 'shared scene sunlight, all ground families; no per-family light linking'
    for key in keys:
        assert manifest['families'][key]['field_root_count'] == baseline['families'][key]['field_root_count'], 'Lighting changed selected root count'
        plants = manifest['placements'][:baseline['families'][key]['field_root_count']]
        for a, b in zip(plants, baseline['placements']):
            assert a == b, ('Frozen plant transform changed', key, a['index'])
    manifest['distribution_r11'] = r11['distribution_r11'] if field == 'clustered' else None
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return out, manifest

cluster_dir, cluster = render_field('clustered', r11, ('scrub', 'thick_scrub'))
uniform_dir, uniform = render_field('uniform', r8, ('earth', 'oasis'))
out = ROOT / 'work/mediterranean_grass_r12'
out.mkdir(parents=True, exist_ok=True)
manifest = json.loads(json.dumps(cluster))
manifest['families'] = {}
manifest['dry_clumps']['counts'] = {}
manifest['coverage_calibration'] = {}
for key in ('earth', 'scrub', 'thick_scrub', 'oasis'):
    folder, source = (uniform_dir, uniform) if key in ('earth', 'oasis') else (cluster_dir, cluster)
    manifest['families'][key] = dict(source['families'][key])
    manifest['families'][key]['placements_reference'] = str((folder / 'manifest.json').relative_to(ROOT))
    manifest['dry_clumps']['counts'][key] = source['dry_clumps']['counts'][key]
    manifest['coverage_calibration'][key] = source['coverage_calibration'][key]
    for suffix in ('render', 'grass'):
        shutil.copy2(folder / f'{key}_{suffix}.png', out / f'{key}_{suffix}.png')
    manifest['input_sha256'][str((folder / 'manifest.json').relative_to(ROOT))] = hashlib.sha256((folder / 'manifest.json').read_bytes()).hexdigest()
shutil.copy2(cluster_dir / 'soil_control.png', out / 'soil_control.png')
manifest['shared_soil_control_comparison'] = 'compare independent clustered/uniform controls to verify common lighting'
manifest['layout_approved_feedback'] = {'baseline': '91a65c7', 'author': 'Great, I think we have it.', 'scope': 'small-cluster preview layout only; lighting review still pending'}
manifest['stones'] = {'added': False, 'pending': 'earlier stone source/licence identification'}
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R12_ALL_CURRENT_GROUND_FAMILIES_COMPLETE', flush=True)
