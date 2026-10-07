"""Same R14 terrain and occlusion passes; append mixed-size pebbles only."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_mediterranean_grass_r14.py'
code = reference.read_text(encoding='utf-8')
for old,new,count in (
    ('create_mediterranean_stones_r14.py','create_mediterranean_stones_r15.py',1),
    ('work/mediterranean_grass_r14','work/mediterranean_grass_r15',2),
):
    assert code.count(old)==count,(old,code.count(old))
    code=code.replace(old,new)
anchor="\nexec(compile(code, str(reference), 'exec'), scope)"
assert code.count(anchor)==1
# Preflight the frozen original authoring source as well as its append wrapper.
insertion="""
dependency_anchor = "asset_inputs += [ROOT / 'tools/create_mediterranean_stones_r15.py']"
assert code.count(dependency_anchor)==1
code=code.replace(dependency_anchor,dependency_anchor + "\\nasset_inputs += [ROOT / 'tools/create_mediterranean_stones_r14.py']")
light_anchor = "code = reference.read_text(encoding='utf-8')"
assert code.count(light_anchor)==1
code=code.replace(light_anchor,light_anchor + "\\ncode = code.replace('mediterranean_terrain_lighting_r12.json','mediterranean_terrain_lighting_r15.json')")
code=code.replace("manifest['lighting_preset'] = 'tools/mediterranean_terrain_lighting_r12.json'", "manifest['lighting_preset'] = 'tools/mediterranean_terrain_lighting_r15.json'")
"""
code=code.replace(anchor,insertion+anchor)
scope={'__file__':str(Path(__file__)),'__name__':'r15_shared_renderer'}
exec(compile(code,str(reference),'exec'),scope)
out=ROOT/'work/mediterranean_grass_r15'
manifest=json.loads((out/'manifest.json').read_text())
manifest['input_sha256'][reference.relative_to(ROOT).as_posix()]=hashlib.sha256(reference.read_bytes()).hexdigest()
baseline_path=ROOT/'work/mediterranean_grass_r14/manifest.json'
baseline=json.loads(baseline_path.read_text())
for key,stones in manifest['stones'].items():
    assert stones['placements'][:64]==baseline['stones'][key]['placements']
    assert stones['material']==baseline['stones'][key]['material']
manifest['input_sha256'][baseline_path.relative_to(ROOT).as_posix()]=hashlib.sha256(baseline_path.read_bytes()).hexdigest()
manifest['stone_review']='All approved R14 stones preserved;128 mixed-size additions per family, with real vegetation occlusion.'
manifest['lighting_only_change']='R14 Sun8 to common Sun12; sky, orientation, shaders, camera and finishing unchanged'
manifest['author_approval_r14']={'commit':'aa0139a','quote':"That's good, don't remove from this, but add more of varying sizes.",'scope':'preview appearance, not native export/install'}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('R15_MANIFEST_COMPLETE',flush=True)
