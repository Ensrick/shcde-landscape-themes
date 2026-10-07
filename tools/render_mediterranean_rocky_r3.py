"""Headless preview: grass/stones 1.25x, grass coverage 2/5/25/55/80.

Reuse frozen R2 scene assembly, retain source shader grain and common lighting.
Final earthy soil tone is applied by preview_terrain_scale_r4.py. No install.
"""
from pathlib import Path
import ast,hashlib,json,shutil,sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/mediterranean_rocky_r3'
PRESET=ROOT/'tools/mediterranean_terrain_lighting_r15.json'
R8=ROOT/'tools/render_mediterranean_grass_r8.py'
R11=ROOT/'tools/render_mediterranean_grass_r11.py'
R12=ROOT/'tools/render_mediterranean_grass_r12.py'
BASE=ROOT/'work/mediterranean_rocky_r2/manifest.json'
baseline=json.loads(BASE.read_text())
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
asset_inputs=[p for name in ('dirt','grass_medium_01','grass_medium_02')
              for p in sorted((ROOT/'assets_src'/f'{name}_4k').rglob('*')) if p.is_file()]
asset_inputs += [ROOT/'tools'/name for name in ('create_mediterranean_stones_rocky_r2.py','mediterranean_surface_detail_r2.py')]
asset_hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in asset_inputs}
preflight=check({'input_sha256':asset_hashes})
patch_code=next(ast.literal_eval(n.value) for n in ast.parse(R11.read_text()).body
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='patch_code' for t in n.targets))
lighting_setup=next(ast.literal_eval(n.value) for n in ast.walk(ast.parse(R12.read_text()))
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='setup' for t in n.targets))
lighting_setup=lighting_setup.replace('mediterranean_terrain_lighting_r12.json',PRESET.name)


def render_field(key,target,seed,stone_seed=None):
    out_rel=f'work/mediterranean_rocky_r3_{key}'
    code=R8.read_text(encoding='utf-8')
    def replace(old,new,count=1):
        nonlocal code
        assert code.count(old)==count,(old,code.count(old),count)
        code=code.replace(old,new)
    replace("\"'work/mediterranean_grass_r8'\"",repr("'"+out_rel+"'"))
    replace("out = ROOT / 'work/mediterranean_grass_r8'",f"out = ROOT / '{out_rel}'")
    old_targets={'earth':.02,'rocky':.05,'scrub':.30,'thick_scrub':.60,'oasis':.90}
    import math
    density=baseline['families'][key]['field_root_count']/256. * math.log(1-target)/math.log(1-old_targets[key]) / (1.25**2)
    replace("[('earth', 'Almost bare', .15), ('scrub', 'Thin', 32), ('thick_scrub', 'Medium', 81.828125), ('oasis', 'Thick', 204)]",
            repr([('scrub',key.title()+f' - {target:.0%} grass',density)]))
    replace("'scrub': .30",f"'scrub': {target}",2)
    replace("manifest['families']['earth']['field_visible_root_count'] = 10\nmanifest['families']['earth']['note'] = 'only small_b plants among first38 roots; about0.04 small tufts/tile'",'')
    if key!='oasis':
        replace("points = cache['points']",patch_code.replace('26090609',str(seed)))
    if key in ('earth','rocky'):
        replace('<= .005','<= .001')
    detail_code="""
import importlib.util
surface_path=ROOT/'tools/mediterranean_surface_detail_r2.py'
surface_spec=importlib.util.spec_from_file_location('surface_detail_r2',surface_path)
surface=importlib.util.module_from_spec(surface_spec)
surface_spec.loader.exec_module(surface)
surface_record=surface.grass_detail(materials)
inputs += [surface_path]
"""
    shader_anchor='# Continuous 16x16 periodic best-candidate distribution; no per-tile insets.'
    edits=[(shader_anchor,detail_code+shader_anchor,1),
           ('scale = .50 * .85 * 1.30 *', 'scale = 1.25 * .50 * .85 * 1.30 *',1)]
    colour_old="obj.color = (1. if random.Random(164000 + index).random() < .08 else 0., 1., 1., 1.)"
    colour_new="is_dry = random.Random(164000 + index).random() < .08\n    is_dark = " + repr(key in ('earth','rocky')) + " and not is_dry and random.Random(285000+index).random() < .24\n    obj.color = (float(is_dry),float(is_dark),1.,1.)"
    edits.append((colour_old,colour_new,1))
    if stone_seed is not None:
        count=992 if key=='rocky' else 192
        rock_setup=f"""
import importlib.util
stone_path=ROOT/'tools/create_mediterranean_stones_rocky_r2.py'
stone_spec=importlib.util.spec_from_file_location('original_rocky_r2',stone_path)
helper=importlib.util.module_from_spec(stone_spec)
stone_spec.loader.exec_module(helper)
stone_collection,stone_objects,stone_record=helper.create_stones(scene,seed={stone_seed},count={count})
# Scale about each buried base; no translated sprite layers or floating stones.
for stone in stone_objects:
    for axis in range(3):
        stone.matrix_world.col[axis] *= 1.25
    stone.matrix_world.translation.z *= 1.25
for placement in stone_record['placements']:
    placement['size_metres'] *= 1.25
    placement['above_ground_height_metres'] *= 1.25
    placement['root'][2] *= 1.25
for placement,stone in zip(stone_record['placements'],stone_objects):
    placement['matrix_world']=[list(row) for row in stone.matrix_world]
stone_record['size_multiplier_from_installed']=1.25
stone_record['size_metres_range']=[v*1.25 for v in stone_record['size_metres_range']]
stone_record['height_caps_metres']={{key:value*1.25 for key,value in stone_record['height_caps_metres'].items()}}
# Slightly lower limestone albedo; keep bumps, random mineral grain and shine.
material=stone_objects[0].data.materials[0]
shader=material.node_tree.nodes['Principled BSDF']
color=shader.inputs['Base Color']
old=color.links[0].from_socket
hsv=material.node_tree.nodes.new('ShaderNodeHueSaturation')
hsv.inputs['Value'].default_value=.88
material.node_tree.links.new(old,hsv.inputs['Color'])
material.node_tree.links.new(hsv.outputs['Color'],color)
stone_record['material']['linear_albedo_value_multiplier_from_installed']=.88
inputs += [stone_path]
"""
        edits += [('calibration_results = {}',rock_setup+'calibration_results = {}',1),
                  ('        ground.hide_render = True','        stone_collection.hide_render = True\n        ground.hide_render = True',1),
                  ('    ground.hide_render = False\n    families[family_index]',
                   '    ground.hide_render = False\n    stone_collection.hide_render = False\n    families[family_index]',1)]
        done="    print('GRASS_DENSITY_COMPLETE', key, flush=True)"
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
        edits += [(done,proof+done,1),("set_grass_visible(0, 'soil')","set_grass_visible(0, 'soil')\nstone_collection.hide_render = True",1)]
    # Edit the expanded R1 scene only after R8 has built its checked changes.
    setup=lighting_setup+f'\nscene_edits={edits!r}\nfor old,new,expected in scene_edits:\n    assert code.count(old)==expected,(old,code.count(old))\n    code=code.replace(old,new)\n'
    anchor="scope = {'__file__': str(reference), '__name__': 'r8_reference'}"
    replace(anchor,setup+'\n'+anchor)
    scope={'__file__':str(Path(__file__)),'__name__':f'rocky_r2_{key}'}
    exec(compile(code,str(R8),'exec'),scope)
    folder=ROOT/out_rel
    m=json.loads((folder/'manifest.json').read_text())
    m['families']={key:m['families']['scrub']}
    m['coverage_calibration']={key:m['coverage_calibration']['scrub']}
    m['dry_clumps']['counts']={key:m['dry_clumps']['counts']['scrub']}
    m['changes_from_r7']['coverage_targets']={key:target}
    m['lighting']=json.loads(PRESET.read_text())
    m['lighting_preset']=PRESET.relative_to(ROOT).as_posix()
    m['soil_settings_identical_to_r5']=False
    m['soil_material_identical_to_r5']=True
    m['distribution']=scope['scope'].get('patch_record',{'seed':90270,'method':'original uniform R8 candidate order'})
    m['stones']=scope['scope'].get('stone_record',None)
    m['surface_detail']=scope['scope']['surface_record']
    count=m['families'][key]['field_root_count']
    m['surface_detail']['dark_green_clumps']={'probability':.24 if key in ('earth','rocky') else 0.,
        'seed_offset':285000,'count':sum(bool(obj.color[1]) for obj in scope['scope']['objects'][:count]),'no_dry_plants_recoloured':True}
    m['input_sha256'].update(asset_hashes)
    for p in (R8,R11,R12,PRESET,BASE,Path(__file__),ROOT/'tools/check_asset_provenance.py'):
        m['input_sha256'][p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    m['provenance']=check(m)
    m['size_multiplier_from_installed']=1.25
    m['preview_scope']='Continuous material/distribution field; native neighbours and transitions not exported/tested.'
    m['preserved_baseline']='Installed R1 source shaders and common sunlight/camera retained; grass and buried stones 1.25x; Earth/Rocky2/5%, Thin/Thick/Oasis25/55/80% coverage.'
    (folder/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    OUT.mkdir(parents=True,exist_ok=True)
    for suffix in ('render','grass') + (('stones_visible','stones_isolated') if stone_seed is not None else ()):
        shutil.copy2(folder/f'scrub_{suffix}.png',OUT/f'{key}_{suffix}.png')
    shutil.copy2(folder/'soil_control.png',OUT/f'{key}_soil_control.png')
    return folder,m


selected=sys.argv[sys.argv.index('--family')+1] if '--family' in sys.argv else 'all'
results={key:render_field(key,target,seed,stone_seed) for key,target,seed,stone_seed in
    (('earth',.02,26090632,None),('rocky',.05,26090631,26090624),
     ('scrub',.25,26090609,26090621),('thick_scrub',.55,26090609,26090622),('oasis',.80,90270,26090623)) if selected in ('all',key)}
summary={'state':'PROPOSED','installed':False,'native_tile_export':False,
    'lighting_preset':PRESET.relative_to(ROOT).as_posix(),
    'families':{key:m['families'][key] for key,(folder,m) in results.items()},
    'manifests':{key:(folder/'manifest.json').relative_to(ROOT).as_posix() for key,(folder,m) in results.items()}}
(OUT/'manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
print('ROCKY_R2_ALL_FIVE_FAMILIES_COMPLETE',flush=True)
