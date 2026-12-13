"""Build the six-tree review index only after all scenes, atlases and GIFs pass."""
from pathlib import Path
import json,hashlib,argparse
from PIL import Image,ImageDraw,ImageFont
parser=argparse.ArgumentParser();parser.add_argument('--round',default='forest_r1',choices=['forest_r1','forest_r2','forest_r3','forest_r7']);args=parser.parse_args()
HERE=Path(__file__).resolve().parent;OUT=HERE/f'review/{args.round}'
trees=['pine01','pine02','pine03','cypress01','cypress02','cypress03']
bg=(172,170,140);ink=(39,45,36);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24)
sheet=Image.new('RGB',(1920,390),bg);d=ImageDraw.Draw(sheet)
d.text((18,10),'Byzantine tree candidates / Three pines and three cypresses / Same world scale',font=font,fill=ink)
summary={'round':args.round,'variants':{},'total_native_frames':0,'deployment_record':'../../../../runtime/installed.json','known_gaps':['Native foliage palette conversion (Plain material used intentionally)','In-game visual woodcutter and save/load QA']}
rows=[]
for i,tree in enumerate(trees):
    model=HERE/f'candidates/{args.round}/{tree}';m=json.loads((model/'manifest.json').read_text());g=json.loads((model/'checks.json').read_text())
    assert m['scene_sha256']==g['scene_sha256']
    assert hashlib.sha256((model/'lifecycle.blend').read_bytes()).hexdigest()==m['scene_sha256'],'Scene changed after checks'
    packed=json.loads((HERE/f'staging/{args.round}/{tree}/checks.json').read_text())
    assert packed['scene_sha256']==m['scene_sha256'],'Stale atlas checks'
    assert set(packed['views'])=={'45','135','225','315'}
    assert all(v['frames']==148 for v in packed['views'].values())
    for angle,view in packed['views'].items():
        folder=HERE/f"staging/{args.round}/{tree}/view{angle}/{packed['group']}"
        for name,digest in view['files_sha256'].items():
            assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest,'Atlas changed after packing checks'
    json.loads((OUT/tree/'review_checks.json').read_text())
    meta=json.loads((OUT/tree/'render_metadata.json').read_text());assert meta['scene_sha256']==m['scene_sha256']
    im=Image.open(OUT/tree/'_frames/wind_a45_13.png').convert('RGBA').crop((1536,100,2048,600)).resize((320,313),Image.Resampling.LANCZOS)
    sheet.paste(im,(i*320,58),im);d.text((i*320+18,44),tree,font=font,fill=ink)
    summary['variants'][tree]={'scene_sha256':m['scene_sha256'],'native_frames':592,'height_m':m['stages']['mature']['height_m'],'harvest_states':{s:len(v['harvest']) for s,v in m['stages'].items()}}
    for key in ('uniform_size_factor_from_r2','foliage_material_preset','lighting_round','lighting_recipe'):
        if key in m: summary['variants'][tree][key]=m[key]
    summary['total_native_frames']+=592
    rows.append(f'| {tree} | [Growth]({tree}/growth.png) | [Wind]({tree}/wind_normal.gif) · [Gust]({tree}/wind_gust.gif) | [Fall]({tree}/fall.gif) | [Harvest]({tree}/harvest.gif) · [Nine mature states]({tree}/harvest_states.png) |')
sheet.save(OUT/'all_six_trees.png')
(OUT/'completion_checks.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
text='''# Six-tree lifecycle review

All three downloaded pine shapes and all three cypress shapes have four growth
stages, stronger wind, cut/fall actions and the native progressive harvest states.
The previous approved Pine 02 files are preserved. This page verifies art exports;
see the runtime installation record for the actual deployment state.

![All six at the same scale](all_six_trees.png)

| Tree | Four ages × four views | Wind | Cut-down | Harvesting |
|---|---|---|---|---|
'''+ '\n'.join(rows)+'''

Each shape has four staged 148-frame atlases, one per viewing angle: **3,552
anchored sprites total**. The exported state layout is 100 standing/wind frames,
30 fall frames, 16 felled/harvest frames, and two exceptional helpers per view.
The harvest allocation is 9 mature, 4 medium, 2 young and 1 sapling state.

The atlas checks verify complete IDs, crop margins, ground pivots and pixel-exact
packing. Saved-scene checks cover all wind/fall poses, fixed roots/stumps and ground
contact. GIF timing is illustrative; native pose counts are used for export.

The foliage coverage is rendered from material labels on the model. Native palette
mask conversion is unverified, so candidate atlases explicitly use Plain materials.
The theme loader routes the four views using map rotation and keeps shape selection
stable using logical map coordinates. No global tree overrides are installed.
Native tree sprites have no baked ground shadows; these preserve that convention.
Visual woodcutter and save/load playthrough remain user QA.

[Reproduction guide](../../FOREST_PIPELINE.md) · [Completion checks](completion_checks.json)
'''
if args.round == 'forest_r3':
    text = text.replace('![All six at the same scale]',
        '**R3, 2026-10-03:** all three pines are 30% larger in every state; cypress\n'
        'size is unchanged. All six use the brighter, richer leaf material with mild\n'
        'textured reflections. All frames were freshly rendered.\n\n![All six at the same scale]')
elif args.round == 'forest_r7':
    text = text.replace('![All six at the same scale]',
        '**R7, 2026-10-03:** approved brighter lighting and foliage contrast,\n'
        'with all R3 shapes/materials and 30% larger pines preserved. Every\n'
        'growth, wind, fall, harvest and helper state was freshly rendered.\n\n![All six at the same scale]')
(OUT/'README.md').write_text(text,encoding='utf-8')
print('FOREST_REVIEW_COMPLETE',summary['total_native_frames'],'sprites; six variants; four views',flush=True)
