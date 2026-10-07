"""R14: small embedded pebbles, independent layouts, actual 3D occlusion proof."""
from pathlib import Path
import ast, hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r13.py'
code = reference.read_text(encoding='utf-8')

def replace(old, new, count=1):
    global code
    assert code.count(old) == count, (old, code.count(old))
    code = code.replace(old, new)

node = next(n for n in ast.parse(code).body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == 'extra' for t in n.targets))
extra = ast.literal_eval(node.value)
old = 'stone_collection, stone_objects, stone_record = stone_helper.create_stones(scene)'
assert extra.count(old) == 1
extra = extra.replace(old, '''stone_sets = {key: stone_helper.create_stones(scene, seed=seed)
              for key, seed in (('scrub',26090621),('thick_scrub',26090622),('oasis',26090623))}
def select_stones(key):
    for name, (collection, objects, record) in stone_sets.items():
        collection.hide_render = name != key
    return stone_sets.get(key, stone_sets['scrub'])
stone_collection, stone_objects, stone_record = select_stones('earth')''')
old = "stone_collection.hide_render = (key == 'earth')"
assert extra.count(old) == 1
extra = extra.replace(old, 'stone_collection, stone_objects, stone_record = select_stones(key)')
# The extra script edits the fully expanded R1 scene, after R8/R12 changes.
extra += '''
done_anchor = "    print('GRASS_DENSITY_COMPLETE', key, flush=True)"
assert code.count(done_anchor) == 1
occlusion_proof = """
    if key != 'earth':
        ground.is_holdout = True
        view = scene.view_layers[0].layer_collection
        for col in field_collections:
            view.children[col.name].holdout = True
        scene.render.filepath = str(OUT / f'{key}_stones_visible.png')
        bpy.ops.render.render(write_still=True)
        for col in field_collections:
            view.children[col.name].holdout = False
        set_grass_visible(0, key)
        scene.render.filepath = str(OUT / f'{key}_stones_isolated.png')
        bpy.ops.render.render(write_still=True)
        set_grass_visible(count, key)
        ground.is_holdout = False
"""
code = code.replace(done_anchor, occlusion_proof + done_anchor)
'''
replace(ast.get_source_segment(code, node.value), repr(extra))
replace('create_mediterranean_stones.py', 'create_mediterranean_stones_r14.py', 2)
replace('work/mediterranean_grass_r13', 'work/mediterranean_grass_r14', 2)
replace("scope['scope']['stone_record']", "{key: data[2] for key, data in scope['scope']['stone_sets'].items()}")
replace("manifest['stones']['shown_on'] = ['scrub','thick_scrub','oasis']", "manifest['stone_layouts_independent'] = True")
# Copy per-family diagnostic layers while the combined family manifest is assembled.
old = "exec(compile(code, str(reference), 'exec'), scope)"
replace(old, """diagnostic_anchor = "    manifest['coverage_calibration'][key] = source['coverage_calibration'][key]"
diagnostic_code = """ + repr("""
    if key != 'earth':
        for suffix in ('stones_visible','stones_isolated'):
            shutil.copy2(folder / f'{key}_{suffix}.png', out / f'{key}_{suffix}.png')
""") + """
assert code.count(diagnostic_anchor) == 1
code = code.replace(diagnostic_anchor, diagnostic_anchor + diagnostic_code)
""" + old)
scope = {'__file__': str(Path(__file__)), '__name__': 'r14_shared_renderer'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r14'
manifest = json.loads((out / 'manifest.json').read_text())
# R13 combined manifest inherits the clustered set; each set contains all three
# deterministic layouts, also instantiated identically in the uniform pass.
manifest['input_sha256'][reference.relative_to(ROOT).as_posix()] = hashlib.sha256(reference.read_bytes()).hexdigest()
manifest['stone_review'] = 'Smaller and lower; per-family seeds; holdout diagnostic rendered in the full 3D scene.'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R14_MANIFEST_COMPLETE', flush=True)
