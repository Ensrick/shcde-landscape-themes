"""Headless R6 probes: sparse Earth stones, grassier Rocky, slender grass trial.

Retains verified R3 geometry/shaders/light. The separate R6 finish addresses
shadow-like black specks. Never writes to old source fields or the game.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
variant = sys.argv[sys.argv.index('--variant') + 1] if '--variant' in sys.argv else 'standard'
assert variant in ('standard', 'slender')
reference = ROOT / 'tools/render_mediterranean_rocky_r3.py'
code = reference.read_text(encoding='utf-8')


def replace(old, new, count=1):
    global code
    assert code.count(old) == count, (old, code.count(old), count)
    code = code.replace(old, new)


replace('work/mediterranean_rocky_r3', f'work/terrain_shadow_r6/{variant}_src', 2)
replace("('earth',.02,26090632,None),('rocky',.05,26090631,26090624)",
        "('earth',.02,26090632,26090743),('rocky',.10,26090631,26090624)")
selection = '''
# Preserve full deterministic authoring records, but render only a size-balanced subset.
if key == 'earth':
    selected_stones = [i for i in range(len(stone_objects)) if i % 4 == 0]
elif key == 'rocky':
    stone_rng = __import__('random').Random(26090744)
    selected_stones = []
    for category, keep in [('larger',9),('medium',121),('small',470)]:
        choices = [p['index'] for p in stone_record['placements'] if p['size_category'] == category]
        selected_stones += stone_rng.sample(choices, keep)
else:
    selected_stones = list(range(len(stone_objects)))
selected_set = set(selected_stones)
for i,obj in enumerate(stone_objects):
    obj.hide_render = i not in selected_set
stone_record['rendered_root_count'] = len(selected_stones)
stone_record['selected_indices'] = sorted(selected_stones)
stone_record['selection_size_mix'] = dict((category,sum(stone_record['placements'][i]['size_category']==category for i in selected_stones)) for category in ('small','medium','larger'))
'''
# Inject a literal post-generation scene edit into the already checked R3 assembly.
anchor = "    shader_anchor='# Continuous 16x16 periodic best-candidate distribution; no per-tile insets.'"
before = 'for stone in stone_objects:\n    for axis in range(3):'
script = selection + '\n' + before
# The scene's family key is embedded by the R3 renderer's f-string assembly.
script = script.replace("if key == 'earth':", "if {key!r} == 'earth':").replace("elif key == 'rocky':", "elif {key!r} == 'rocky':")
replace(before, script)
if variant == 'slender':
    # Taller, narrower tufts; do not enlarge the broad footprint into bush shapes.
    injection = "\n    edits += [('Matrix.Diagonal((1., 1., 2., 1.))','Matrix.Diagonal((.9, .9, 2.4, 1.))',1), ('2 * native_h * scale * base_api','2.4 * native_h * scale * base_api',1)]\n"
    replace('    colour_old=', injection + '    colour_old=')
# Remove the family variant switches before inherited source argument handling.
scope = {'__file__': str(Path(__file__).resolve()), '__name__': 'r6_probe'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / f'work/terrain_shadow_r6/{variant}_src'
summary = json.loads((out / 'manifest.json').read_text())
for key, relative in summary['manifests'].items():
    path = ROOT / relative
    manifest = json.loads(path.read_text())
    manifest['input_sha256'][reference.relative_to(ROOT).as_posix()] = hashlib.sha256(reference.read_bytes()).hexdigest()
    manifest['r6_variant'] = variant
    manifest['grass_axes_from_r4'] = [.9, .9, 1.2] if variant == 'slender' else [1., 1., 1.]
    manifest['r6_stone_selection'] = manifest['stones']['rendered_root_count']
    manifest['preview_scope'] = 'R6 source probe only; separate finishing/review needed. Lighting unchanged.'
    (path).write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print('R6_PROBE_COMPLETE', variant, flush=True)
