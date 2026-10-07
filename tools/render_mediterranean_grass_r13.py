"""R11 grass layout + common R12 sunlight + original sparse limestone stones."""
from pathlib import Path
import json, hashlib, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_asset_provenance import check
asset_inputs = [p for name in ('dirt', 'grass_medium_01', 'grass_medium_02')
                for p in sorted((ROOT / 'assets_src' / f'{name}_4k').rglob('*')) if p.is_file()]
asset_inputs += [ROOT / 'tools/create_mediterranean_stones.py']
asset_hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in asset_inputs}
provenance = check({'input_sha256': asset_hashes})
reference = ROOT / 'tools/render_mediterranean_grass_r12.py'
code = reference.read_text(encoding='utf-8')
assert code.count('work/mediterranean_grass_r12') == 2
code = code.replace('work/mediterranean_grass_r12', 'work/mediterranean_grass_r13')
code = code.replace('manifest = dict(cluster)', 'manifest = json.loads(json.dumps(cluster))')
extra = 'root_anchor = \'calibration_results = {}\'\nassert code.count(root_anchor) == 1\nrock_setup = """\nimport importlib.util\nstone_helper_path = ROOT / \'tools/create_mediterranean_stones.py\'\nstone_spec = importlib.util.spec_from_file_location(\'original_mediterranean_stones\', stone_helper_path)\nstone_helper = importlib.util.module_from_spec(stone_spec)\nstone_spec.loader.exec_module(stone_helper)\nstone_collection, stone_objects, stone_record = stone_helper.create_stones(scene)\ninputs += [stone_helper_path]\n"""\ncode = code.replace(root_anchor, rock_setup + root_anchor)\nold = "        ground.hide_render = True"\nassert code.count(old) == 1\ncode = code.replace(old, "        stone_collection.hide_render = True\\n" + old)\nold = "    ground.hide_render = False\\n    families[family_index]"\nassert code.count(old) == 1\ncode = code.replace(old, "    ground.hide_render = False\\n    stone_collection.hide_render = (key == \'earth\')\\n    families[family_index]")\nold = "set_grass_visible(0, \'soil\')"\nassert code.count(old) == 1\ncode = code.replace(old, """set_grass_visible(0, \'soil\')\nground.hide_render = True\nstone_collection.hide_render = False\nscene.render.filepath = str(OUT / \'stones_layer.png\')\nbpy.ops.render.render(write_still=True)\nstone_collection.hide_render = True\nground.hide_render = False""")\n'
anchor = "    replace(anchor, setup + '\\n' + anchor)"
assert code.count(anchor) == 1
code = code.replace(anchor, "    setup += " + repr(extra) + "\n" + anchor)
# Record actual original stone source and complete recipe in each subfield.
anchor = "    manifest['lighting'] = lighting"
assert code.count(anchor) == 1
code = code.replace(anchor, "    manifest['stones'] = scope['scope']['stone_record']\n" + anchor)
code = code.replace("manifest['stones'] = {'added': False, 'pending': 'earlier stone source/licence identification'}",
                    "manifest['stones'] = cluster['stones']\nmanifest['stones']['shown_on'] = ['scrub','thick_scrub','oasis']\nshutil.copy2(cluster_dir / 'stones_layer.png', out / 'stones_layer.png')")
code = code.replace('R12_ALL_CURRENT_GROUND_FAMILIES_COMPLETE', 'R13_ALL_CURRENT_GROUND_FAMILIES_COMPLETE')
scope = {'__file__': str(Path(__file__)), '__name__': 'r13_shared_renderer'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/mediterranean_grass_r13'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['input_sha256'][str(reference.relative_to(ROOT))] = hashlib.sha256(reference.read_bytes()).hexdigest()
manifest['lighting_preset'] = 'tools/mediterranean_terrain_lighting_r12.json'
manifest['input_sha256'].update(asset_hashes)
manifest['provenance'] = provenance
manifest['input_sha256']['tools/check_asset_provenance.py'] = hashlib.sha256((ROOT / 'tools/check_asset_provenance.py').read_bytes()).hexdigest()
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R13_MANIFEST_COMPLETE', flush=True)
