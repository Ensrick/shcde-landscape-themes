"""Package all six strengthened tree shapes for the existing per-map theme plugin."""
from pathlib import Path
import json,hashlib,shutil,argparse
parser=argparse.ArgumentParser();parser.add_argument('--round',default='forest_r2',choices=['forest_r1','forest_r2','forest_r3','forest_r7']);args=parser.parse_args()
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
OUT=ROOT/'build/themes/byzantine/trees';OUT.mkdir(parents=True,exist_ok=True)
rows=['# LandscapeThemes trees/1; native images are 1-based; table frame IDs are 0-based',
      '# variant\tgm\tframe\tatlas\tx\ty\tw\th\tpivotX\tpivotY\tppu\tmaterial\tview']
manifest={'schema':'landscape_theme_trees/1','render_round':args.round,'views':[45,135,225,315],'native_frames':3552,'variants':[],'files':[]}
for tree in ('pine01','pine02','pine03','cypress01','cypress02','cypress03'):
    gm=29 if tree.startswith('pine') else 30;group='tree_birch' if gm==29 else 'tree_pine'
    model=json.loads((HERE/f'candidates/{args.round}/{tree}/manifest.json').read_text())
    check=json.loads((HERE/f'staging/{args.round}/{tree}/checks.json').read_text())
    assert check['scene_sha256']==model['scene_sha256']
    for angle in manifest['views']:
        source=HERE/f'staging/{args.round}/{tree}/view{angle}/{group}'
        for name,digest in check['views'][str(angle)]['files_sha256'].items():assert hashlib.sha256((source/name).read_bytes()).hexdigest()==digest
        atlas=json.loads((source/'atlas.json').read_text());assert atlas['pixelsPerUnit']==64 and atlas['material']=='Plain'
        assert [f['name'] for f in atlas['frames']]==[f'{group}-{i}' for i in range(148)]
        target=OUT/tree/f'view{angle}';target.mkdir(parents=True,exist_ok=True);shutil.copy2(source/'atlas.png',target/'atlas.png')
        for i,f in enumerate(atlas['frames']):
            r=f['rect'];p=f['pivot']
            rows.append('\t'.join(map(str,(tree,gm,i,f'{tree}/view{angle}/atlas.png',r['x'],r['y'],r['w'],r['h'],p['x'],p['y'],64,'Plain',angle))))
    variant={'name':tree,'gm':gm,'frames':592,'scene_sha256':model['scene_sha256']}
    for key in ('uniform_size_factor_from_r2','foliage_material_preset','lighting_round','lighting_recipe'):
        if key in model: variant[key]=model[key]
    manifest['variants'].append(variant)
(OUT/'trees.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')
(OUT/'CREDITS.txt').write_text('''Tree source credits
Pine: Trio of Large Pine Trees, philogixstudio
https://www.cgtrader.com/free-3d-models/plant/conifer/trio-of-large-pine-trees
Cypress: New Plant Mediterranean Italian Cypress Tree, PANDORA-Land
https://www.cgtrader.com/free-3d-models/plant/conifer/new-plant-mediterranean-italian-cypress-tree
Downloaded source models/textures retained privately. This folder contains rendered
mod sprites, not the source-model pack. Source/license records: art/trees/README.md.
Growth, wind, felling and harvest preparation: Landscape Themes project.
''',encoding='utf-8')
files=[OUT/'trees.tsv',OUT/'CREDITS.txt']+[OUT/v['name']/f'view{a}'/'atlas.png' for v in manifest['variants'] for a in manifest['views']]
for path in files:manifest['files'].append({'path':path.relative_to(OUT).as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('TREE_THEME_PACKAGE_READY: six variants, 3552 native frames, four map rotations',flush=True)
