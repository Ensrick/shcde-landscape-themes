"""Headless R7 source material review over unchanged standard R6 geometry."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_terrain_shadow_r6.py'
code = reference.read_text(encoding='utf-8')
assert "variant in ('standard', 'slender')" in code
assert '--variant' not in sys.argv or sys.argv[sys.argv.index('--variant') + 1] == 'standard'
assert code.count('work/terrain_shadow_r6/') == 2
code = code.replace('work/terrain_shadow_r6/', 'work/terrain_texture_r7/')

# R6 expands the frozen R3 scene assembly; add material edits to that assembly
# before its provenance preflight and before its scene code is generated.
injection = '''
extra_inputs = sorted(p for p in (ROOT/'assets_src/terrain_texture_r7').iterdir() if p.is_file())
extra_inputs += [ROOT/'tools/terrain_texture_material_r7.py', ROOT/'tools/prepare_terrain_texture_r7.py']
anchor = 'asset_hashes={p.relative_to(ROOT).as_posix()'
assert code.count(anchor) == 1
code = code.replace(anchor, 'asset_inputs += ' + repr(extra_inputs) + '\\n' + anchor)
old = 'surface_record=surface.grass_detail(materials)'
new = old + "\\ntexture_path=ROOT/'tools/terrain_texture_material_r7.py'\\ntexture_spec=importlib.util.spec_from_file_location('texture_material_r7',texture_path)\\ntexture_material=importlib.util.module_from_spec(texture_spec)\\ntexture_spec.loader.exec_module(texture_material)\\ntexture_record=dict(soil=texture_material.soil(ground.data.materials[0]))\\ninputs += texture_material.INPUTS"
assert code.count(old) == 1
code = code.replace(old, new)
old = "stone_record['material']['linear_albedo_value_multiplier_from_installed']=.88"
assert code.count(old) == 1
code = code.replace(old, old + "\\ntexture_record['stones']=texture_material.stone(material)")
old = "m['surface_detail']=scope['scope']['surface_record']"
assert code.count(old) == 1
code = code.replace(old, old + "\\n    m['r7_texture_material']=scope['scope']['texture_record']")
'''
# Serialize file paths through relative Path expressions, never a personal path
# or a PosixPath/WindowsPath repr that is unavailable inside the scene script.
injection = injection.replace("repr(extra_inputs)", "repr([p.relative_to(ROOT).as_posix() for p in extra_inputs])")
injection = injection.replace("'asset_inputs += ' +", "'asset_inputs += [ROOT/p for p in ' +")
injection = injection.replace("+ '\\n' + anchor", "+ ']\\n' + anchor")
anchor = "code = reference.read_text(encoding='utf-8')"
assert code.count(anchor) == 1
code = code.replace(anchor, anchor + '\n' + injection)
scope = {'__file__': str(Path(__file__).resolve()), '__name__': 'r7_texture_probe'}
exec(compile(code, str(reference), 'exec'), scope)

out = ROOT / 'work/terrain_texture_r7/standard_src'
summary = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
for key, relative in summary['manifests'].items():
    path = ROOT / relative
    manifest = json.loads(path.read_text(encoding='utf-8'))
    manifest['input_sha256'][reference.relative_to(ROOT).as_posix()] = hashlib.sha256(reference.read_bytes()).hexdigest()
    manifest['preview_scope'] = 'R7 source albedo/mineral roughness only, unchanged standard R6 shapes/placement/lighting; not installed.'
    manifest['preserved_baseline'] = 'Standard R6 geometry: Earth2%, Rocky10%, Thin25%, Thick55%, Oasis80%; uniform1.25 grass/stone base size.'
    path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print('R7_TEXTURE_COMPLETE', flush=True)
