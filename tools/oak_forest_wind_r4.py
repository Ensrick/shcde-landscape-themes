"""Wind-only oak review: reuse the forest field, preserve approved R3 lifecycle.

Headless Blender 5.2: --python this_file -- build|check.
Output is a review candidate, never a release or installation.
"""
from pathlib import Path
import hashlib, json, math, sys
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_asset_provenance import check as provenance_check

SOURCE = ROOT / 'work/kermes_oak_r3'
OUT = ROOT / 'work/kermes_oak_wind_r4'
SOURCE_SHA = '2458cf253300e56dd1fbb4ce8bf740481729df6135a63a6ca583a72947ae5fd8'
STAGES = ('sapling', 'young', 'medium', 'mature')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def dump(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode('utf-8')

def coordinates(data):
    a = np.empty(len(data) * 3, np.float32)
    data.foreach_get('co', a)
    return a.reshape(-1, 3)

def curves(data):
    action = data.animation_data.action if data.animation_data else None
    if not action:
        return []
    return [fc for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves]

def simple(value):
    if isinstance(value, (bool, int, float, str)) or value is None:
        return value
    try:
        return list(value)
    except TypeError:
        return str(value)

def motion_record(data):
    return [[fc.data_path, fc.array_index,
             [[list(k.co), k.interpolation, list(k.handle_left), list(k.handle_right)]
              for k in fc.keyframe_points]] for fc in curves(data)]

def mesh_record(mesh, basis_only=False):
    keys = mesh.shape_keys
    a = coordinates(keys.key_blocks['Basis'].data if keys else mesh.vertices)
    uv = {}
    for layer in mesh.uv_layers:
        values = np.empty(len(layer.data) * 2, np.float32)
        layer.data.foreach_get('uv', values)
        uv[layer.name] = digest(values.tobytes())
    record = {'basis': digest(a.tobytes()), 'uv': uv,
              'polygons': digest(dump([[list(p.vertices), p.material_index, p.use_smooth]
                                       for p in mesh.polygons])),
              'materials': [m.name if m else None for m in mesh.materials]}
    if keys and not basis_only:
        record['keys'] = {k.name: digest(coordinates(k.data).tobytes()) for k in keys.key_blocks}
        record['curves'] = motion_record(keys)
    return record

def protected():
    """Independent hashes for accepted geometry, action curves and appearance."""
    sc = bpy.context.scene
    sc.frame_set(13)
    objects, standing = {}, {}
    for o in bpy.data.objects:
        row = {'matrix': [list(r) for r in o.matrix_world],
               'parent': o.parent.name if o.parent else None,
               'properties': {k: simple(o[k]) for k in o.keys()}, 'motion': motion_record(o)}
        if o.type == 'MESH':
            row['mesh'] = mesh_record(o.data, o.get('tree_mode') == 'standing')
        if o.type == 'LIGHT':
            row['light'] = [o.data.type, o.data.energy, list(o.data.color),
                            getattr(o.data, 'angle', None), getattr(o.data, 'size', None)]
        (standing if o.get('tree_mode') == 'standing' else objects)[o.name] = digest(dump(row))
    materials = {}
    for m in bpy.data.materials:
        if not m.use_nodes:
            materials[m.name] = digest(dump(list(m.diffuse_color)))
            continue
        nodes = []
        for n in m.node_tree.nodes:
            nodes.append([n.name, n.bl_idname, getattr(n, 'blend_type', None),
                          getattr(n, 'operation', None),
                          n.image.name if n.type == 'TEX_IMAGE' and n.image else None,
                          [[s.identifier, simple(s.default_value)] for s in n.inputs
                           if hasattr(s, 'default_value')]])
        links = [[l.from_node.name, l.from_socket.identifier, l.to_node.name,
                  l.to_socket.identifier] for l in m.node_tree.links]
        materials[m.name] = digest(dump([nodes, links]))
    images = {im.name: digest(bytes(im.packed_file.data)) for im in bpy.data.images if im.packed_file}
    world = [[n.name, n.bl_idname, [[s.identifier, simple(s.default_value)] for s in n.inputs
                                 if hasattr(s, 'default_value')]] for n in sc.world.node_tree.nodes]
    return {'nonstanding_objects': objects, 'standing_basis': standing,
            'materials': materials, 'packed_images': images, 'world': digest(dump(world)),
            'display': [sc.render.engine, sc.view_settings.view_transform,
                        sc.view_settings.look, sc.view_settings.exposure, sc.view_settings.gamma]}

def fields(basis, height):
    weight = np.clip((basis[:, 2] / height - .10) / .90, 0, 1) ** 2
    # Same forest direction/response. Scale by tree height: ~0.073H displacement
    # at key value 1, calibrated to the R7 pine mature relative excursion.
    primary = weight[:, None] * (height * .073) * np.array([1, .35, -.045])
    secondary = np.zeros_like(basis)
    secondary[:, 0] = -.035 * height * weight
    secondary[:, 1] = .060 * height * weight
    secondary[:, 2] = .012 * height * weight * np.sin(basis[:, 0] * 1.4)
    return primary, secondary

def verify_points(basis, actual, height, expected, name):
    assert len(actual) == len(basis) and np.isfinite(actual).all(), (name, 'topology/finite')
    assert np.max(np.abs(actual - expected)) < 3e-5, (name, 'field changed')
    fixed = basis[:, 2] <= height * .10
    if fixed.any():
        assert np.max(np.abs(actual[fixed] - basis[fixed])) < 1e-6, (name, 'root drift')
    assert actual[:, 2].min() >= -.003, (name, 'ground penetration')

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    assert digest((SOURCE / 'lifecycle.blend').read_bytes()) == SOURCE_SHA
    inputs = dict(manifest['input_sha256'])
    for p in (Path(__file__), ROOT / 'art/kermes_oak/review/wind_r4/native_tables.json',
              ROOT / 'art/kermes_oak/review/wind_r4/forest_wind_reference.py.txt'):
        inputs[p.relative_to(ROOT).as_posix()] = digest(p.read_bytes())
    provenance = provenance_check({'input_sha256': inputs})
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE / 'lifecycle.blend'), load_ui=False, use_scripts=False)
    baseline = protected()
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.get('tree_mode') != 'standing':
            continue
        # Detach the candidate's data, including keys; never affect shared helpers.
        o.data = o.data.copy()
        basis = coordinates(o.data.shape_keys.key_blocks['Basis'].data)
        o.data.shape_keys.animation_data_clear()
        for key in list(o.data.shape_keys.key_blocks)[1:]:
            o.shape_key_remove(key)
        height = manifest['stages'][o['growth_stage']]['height_m']
        for name, displacement in zip(('WIND_EXCURSION', 'CROWN_RESPONSE'), fields(basis, height)):
            key = o.shape_key_add(name=name)
            key.slider_min = -1
            key.slider_max = 1
            key.data.foreach_set('co', (basis + displacement).astype(np.float32).ravel())
            for f in range(1, 26):
                key.value = -.6 + 1.2 * (f-1)/24 if name == 'WIND_EXCURSION' else .65*math.sin(2*math.pi*(f-1)/24)
                key.keyframe_insert('value', frame=f)
        for fc in curves(o.data.shape_keys):
            for point in fc.keyframe_points:
                point.interpolation = 'LINEAR'
    assert protected() == baseline, 'Protected R3 appearance/lifecycle changed'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'lifecycle.blend'), compress=True)
    manifest['input_sha256'] = inputs
    manifest['provenance'] = provenance
    manifest['scene_sha256'] = digest((OUT / 'lifecycle.blend').read_bytes())
    manifest['wind_r4'] = {'base_scene_sha256': SOURCE_SHA,
                          'protected': baseline, 'native_excursion_poses': 25,
                          'method': 'Forest R7 continuous root-pinned primary/crown field; own standing wind only',
                          'primary_height_fraction': .073, 'root_pinned_fraction': .10,
                          'source_animation_used_for_standing_wind': False,
                          'fall': 'Approved R3 unchanged; retains historical source-derived branch rebound'}
    manifest['status'] = 'PROPOSED wind-only; one oak shape; no export/install/author approval'
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print('OAK_AUTHORED_WIND_BUILT', manifest['scene_sha256'], flush=True)

def verify():
    manifest = json.loads((OUT / 'manifest.json').read_text(encoding='utf-8'))
    assert digest((OUT / 'lifecycle.blend').read_bytes()) == manifest['scene_sha256']
    provenance = provenance_check(manifest)
    bpy.ops.wm.open_mainfile(filepath=str(OUT / 'lifecycle.blend'), load_ui=False, use_scripts=False)
    assert protected() == manifest['wind_r4']['protected'], 'Saved protected state differs'
    standing = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('tree_mode') == 'standing']
    assert len(standing) == 8
    rows, poses = [], {}
    for f in np.linspace(1, 25, 97):
        bpy.context.scene.frame_set(int(f), subframe=float(f % 1))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        maxima = {}
        for o in standing:
            height = manifest['stages'][o['growth_stage']]['height_m']
            keys = o.data.shape_keys.key_blocks
            assert set(keys.keys()) == {'Basis', 'WIND_EXCURSION', 'CROWN_RESPONSE'}
            basis = coordinates(keys['Basis'].data)
            primary, secondary = fields(basis, height)
            # Linear key interpolation includes secondary interpolation at quarter poses.
            u = -.6 + 1.2*(f-1)/24
            low = math.floor(f)
            v = np.interp(f, [low, low+1], [.65*math.sin(2*math.pi*(low-1)/24), .65*math.sin(2*math.pi*low/24)])
            expected = basis + primary*u + secondary*v
            mesh = o.evaluated_get(dg).to_mesh()
            actual = coordinates(mesh.vertices)
            verify_points(basis, actual, height, expected, o.name)
            maxima[o.name] = float(np.linalg.norm(actual-basis, axis=1).max())
            if f == int(f):
                poses[o.name, int(f)] = actual.copy()
            o.evaluated_get(dg).to_mesh_clear()
        rows.append({'pose': float(f), 'max_neutral_displacement_m': maxima})
    # Mutation probe: a 1cm moved root must fail, with no write to the scene.
    # Select actual pinned trunk geometry; a leaf card may start above 10%.
    o = next(o for o in standing if o.get('role') == 'TRUNK_BRANCHES')
    basis = coordinates(o.data.shape_keys.key_blocks['Basis'].data)
    height = manifest['stages'][o['growth_stage']]['height_m']
    assert (basis[:, 2] <= height*.10).any(), 'Mutation probe lacks fixed-root vertices'
    wrong = basis.copy(); wrong[np.argmin(basis[:, 2]), 0] += .01
    try:
        verify_points(basis, wrong, height, wrong, o.name)
    except AssertionError as e:
        assert 'root drift' in str(e)
    else:
        raise AssertionError('Root drift mutation was not rejected')
    tables = json.loads((ROOT/'art/kermes_oak/review/wind_r4/native_tables.json').read_text(encoding='utf-8'))['tables']
    playback = {}
    for kind in ('normal', 'gust'):
        order = tables['standing_'+kind]['values_before_terminator']
        assert order[0] == order[-1] and set(order) <= set(range(1,26))
        steps = [float(np.linalg.norm(poses[o.name,b]-poses[o.name,a],axis=1).max())
                 for o in standing for a,b in zip(order,order[1:])]
        playback[kind] = {'table_length': len(order), 'closed': True, 'max_step_m': max(steps),
                          'max_step_native_pixels': max(steps)*2048/45.25}
    result = {'pass': True, 'scene_sha256': manifest['scene_sha256'], 'provenance': provenance,
              'quarter_poses': 97, 'standing_meshes': 8, 'protected_state_equal': True,
              'root_mutation_rejected': True, 'playback': playback, 'samples': rows,
              'limits': 'Not artistic acceptance, rendered binding, exported sprites or live timing proof'}
    (OUT/'checks.json').write_text(json.dumps(result,indent=2)+'\n', encoding='utf-8')
    print('OAK_AUTHORED_WIND_CHECKED', playback, flush=True)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert args in (['build'], ['check']), 'Expected build or check'
    build() if args[0] == 'build' else verify()
