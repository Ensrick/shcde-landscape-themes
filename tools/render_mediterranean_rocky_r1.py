"""Review Rocky10% and Earth5% using the approved R15 common sunny soil."""
from pathlib import Path
import ast, hashlib, json, shutil, sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/mediterranean_rocky_r1'
PRESET=ROOT/'tools/mediterranean_terrain_lighting_r15.json'
R8=ROOT/'tools/render_mediterranean_grass_r8.py'
R11=ROOT/'tools/render_mediterranean_grass_r11.py'
R12=ROOT/'tools/render_mediterranean_grass_r12.py'
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
asset_inputs=[p for name in ('dirt','grass_medium_01','grass_medium_02')
              for p in sorted((ROOT/'assets_src'/f'{name}_4k').rglob('*')) if p.is_file()]
asset_inputs += [ROOT/'tools'/name for name in ('create_mediterranean_stones_r14.py',
    'create_mediterranean_stones_r15.py','create_mediterranean_stones_rocky_r1.py')]
asset_hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in asset_inputs}
preflight=check({'input_sha256':asset_hashes})

patch_code=next(ast.literal_eval(n.value) for n in ast.parse(R11.read_text()).body
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='patch_code' for t in n.targets))
setup_node=next(n for n in ast.walk(ast.parse(R12.read_text())) if isinstance(n,ast.Assign)
    and any(isinstance(t,ast.Name) and t.id=='setup' for t in n.targets))
lighting_setup=ast.literal_eval(setup_node.value).replace('mediterranean_terrain_lighting_r12.json',PRESET.name)


def render_field(public_key, target, seed, with_stones):
    out_rel=f'work/mediterranean_rocky_r1_{public_key}'
    code=R8.read_text(encoding='utf-8')
    def replace(old,new,count=1):
        nonlocal code
        assert code.count(old)==count,(old,code.count(old),count)
        code=code.replace(old,new)
    replace("\"'work/mediterranean_grass_r8'\"",repr("'"+out_rel+"'"))
    replace("out = ROOT / 'work/mediterranean_grass_r8'",f"out = ROOT / '{out_rel}'")
    replace("[('earth', 'Almost bare', .15), ('scrub', 'Thin', 32), ('thick_scrub', 'Medium', 81.828125), ('oasis', 'Thick', 204)]",
            repr([('scrub',public_key.title()+f' - {target:.0%} grass',target*100)]))
    replace("'scrub': .30",f"'scrub': {target}",2)
    replace("manifest['families']['earth']['field_visible_root_count'] = 10\nmanifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'",'')
    replace("points = cache['points']",patch_code.replace('26090609',str(seed)))
    setup=lighting_setup
    if with_stones:
        setup += '''
root_anchor='calibration_results = {}'
assert code.count(root_anchor)==1
rock_setup="""
import importlib.util
stone_helper_path=ROOT/'tools/create_mediterranean_stones_rocky_r1.py'
spec=importlib.util.spec_from_file_location('original_rocky_limestone',stone_helper_path)
helper=importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
stone_collection,stone_objects,stone_record=helper.create_stones(scene)
inputs += [stone_helper_path]
"""
code=code.replace(root_anchor,rock_setup+root_anchor)
old='        ground.hide_render = True'
assert code.count(old)==1
code=code.replace(old,'        stone_collection.hide_render = True\\n'+old)
old='    ground.hide_render = False\\n    families[family_index]'
assert code.count(old)==1
code=code.replace(old,'    ground.hide_render = False\\n    stone_collection.hide_render = False\\n    families[family_index]')
done="    print('GRASS_DENSITY_COMPLETE', key, flush=True)"
assert code.count(done)==1
proof="""
    ground.is_holdout=True
    view=scene.view_layers[0].layer_collection
    for col in field_collections:
        view.children[col.name].holdout=True
    scene.render.filepath=str(OUT/f'{key}_stones_visible.png')
    bpy.ops.render.render(write_still=True)
    for col in field_collections:
        view.children[col.name].holdout=False
    set_grass_visible(0,key)
    scene.render.filepath=str(OUT/f'{key}_stones_isolated.png')
    bpy.ops.render.render(write_still=True)
    set_grass_visible(count,key)
    ground.is_holdout=False
"""
code=code.replace(done,proof+done)
old="set_grass_visible(0, 'soil')"
assert code.count(old)==1
code=code.replace(old,old+'\\nstone_collection.hide_render = True')
'''
    anchor="scope = {'__file__': str(reference), '__name__': 'r8_reference'}"
    replace(anchor,setup+'\n'+anchor)
    scope={'__file__':str(Path(__file__)),'__name__':f'rocky_r1_{public_key}'}
    exec(compile(code,str(R8),'exec'),scope)
    folder=ROOT/out_rel
    manifest=json.loads((folder/'manifest.json').read_text())
    manifest['families']={public_key:manifest['families']['scrub']}
    manifest['coverage_calibration']={public_key:manifest['coverage_calibration']['scrub']}
    manifest['dry_clumps']['counts']={public_key:manifest['dry_clumps']['counts']['scrub']}
    manifest['changes_from_r7']['coverage_targets']={public_key:target}
    manifest['lighting']=json.loads(PRESET.read_text())
    manifest['lighting_preset']=PRESET.relative_to(ROOT).as_posix()
    manifest['soil_settings_identical_to_r5']=False
    manifest['soil_material_identical_to_r5']=True
    manifest['distribution']=scope['scope']['patch_record']
    manifest['stones']=scope['scope'].get('stone_record',None)
    manifest['input_sha256'].update(asset_hashes)
    for p in (R8,R11,R12,PRESET,Path(__file__),ROOT/'tools/check_asset_provenance.py'):
        manifest['input_sha256'][p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    manifest['provenance']=check(manifest)
    manifest['preview_scope']='Continuous material/distribution field only; independent native neighbours and transitions not yet exported or tested.'
    manifest['preserved_baseline']='R15 d6fd152; Thin/Thick/Oasis files untouched; appearance approved by author Grand, not game acceptance.'
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    OUT.mkdir(parents=True,exist_ok=True)
    for suffix in ('render','grass') + (('stones_visible','stones_isolated') if with_stones else ()):
        shutil.copy2(folder/f'scrub_{suffix}.png',OUT/f'{public_key}_{suffix}.png')
    shutil.copy2(folder/'soil_control.png',OUT/f'{public_key}_soil_control.png')
    return folder,manifest

results={key:render_field(key,target,seed,stones) for key,target,seed,stones in
         (('earth',.05,26090632,False),('rocky',.10,26090631,True))}
summary={'state':'PROPOSED','installed':False,'native_tile_export':False,
         'lighting_preset':PRESET.relative_to(ROOT).as_posix(),
         'families':{key:m['families'][key] for key,(folder,m) in results.items()},
         'manifests':{key:(folder/'manifest.json').relative_to(ROOT).as_posix() for key,(folder,m) in results.items()}}
(OUT/'manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
print('ROCKY_R1_AND_EARTH5_COMPLETE',flush=True)
