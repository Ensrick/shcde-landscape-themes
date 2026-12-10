"""Review the two fuller SH1 DE grass sets after the dirt-grass correction.

Source colors are untouched. This composes extracted tiles for comparison only;
it does not import SH1 art into the theme or modify installed game assets.
"""
from pathlib import Path
import argparse
import json
from PIL import Image, ImageDraw, ImageFont
from preview_legacy_terrain import verify_layout, order

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'work/legacy_terrain'
BG = (42,45,43,255)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22)
SMALL = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
TITLE = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',27)
SH1 = json.loads((OUT/'stronghold/inventory.json').read_text())['sprites']
SHC = json.loads((OUT/'crusader/inventory.json').read_text())['sprites']

def patch(base):
    ids={}
    for pattern,(r0,c0) in enumerate(((0,0),(0,4),(4,0),(4,4))):
        for k,(r,c) in enumerate(order(4)):
            ids[r0+r,c0+c]=base+88+pattern*16+k
    im=Image.new('RGBA',(544,320),BG)
    for (r,c),sid in sorted(ids.items(),key=lambda kv:(sum(kv[0]),kv[0][0])):
        tile=Image.open(OUT/'stronghold/tile_land_macros'/f'{sid:04}.png').convert('RGBA')
        rec=SH1[f'tile_land_macros/{sid}']
        x=round(272+(c-r)*32-tile.width*rec['pivot'][0])
        y=round(42+(r+c)*16-tile.height*(1-rec['pivot'][1]))
        im.alpha_composite(tile,(x,y))
    return im.resize((816,480),Image.Resampling.NEAREST)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--greens',action='store_true',help='Show the additional green grass and low ground cover.')
    args=parser.parse_args()
    tables=verify_layout()
    output=Image.new('RGBA',(1700,720),BG);d=ImageDraw.Draw(output)
    heading='Additional grass from the installed Stronghold 1 DE' if args.greens else 'Fuller grass sets from the installed Stronghold 1 DE'
    choices=((28,305,'A. Full green grass'),(864,457,'B. Short, patchy green ground cover')) if args.greens else ((28,609,'A. Golden grass'),(864,761,'B. Pale / straw-colored grass'))
    stem='green_grass' if args.greens else 'other_grass'
    d.text((28,20),heading,font=TITLE,fill='white')
    results={}
    for x,base,label in choices:
        d.text((x,92),label,font=FONT,fill=(235,226,197))
        d.text((x,126),f'SH1 DE tile_land_macros {base}-{base+151}',font=SMALL,fill=(194,201,192))
        output.alpha_composite(patch(base),(x,165))
        # Check that importing source geometry can preserve the target Earth anchors.
        checks=[]
        for k in range(152):
            a=SH1[f'tile_land_macros/{base+k}'];b=SHC[f'tile_land_macros/{305+k}']
            checks.append(a['size'][0]==b['size'][0]==64 and a['ppu']==b['ppu']==64 and
                max(abs(a['size'][i]*a['pivot'][i]-b['size'][i]*b['pivot'][i]) for i in (0,1))<.001)
        assert all(checks)
        results[str(base)]={'label':label,'source_game':'Stronghold 1 DE','frames':152,
            'target_earth_anchor_width_ppu_matches':sum(checks),
            'crusader_same_slots':{305:'Earth',457:'Oasis Grass',609:'Driven Sand',761:'Scrub'}[base],
            'preview_only':True,'installed':False}
    d.text((28,656),'Original colors, identical scale and layout. Offline preview; in-game terrain lighting is not simulated.',font=SMALL,fill=(194,201,192))
    footer='SH1 DE source artwork; offline comparison only. Crusader has different artwork in these slots.' if args.greens else 'These grass sets have not been located in Crusader DE; its corresponding slots contain sand and scrub.'
    d.text((28,688),footer,font=SMALL,fill=(194,201,192))
    output.convert('RGB').save(OUT/f'{stem}_comparison.png')
    (OUT/f'{stem}_findings.json').write_text(json.dumps({'macro_layout':tables,'sets':results},indent=2),encoding='utf-8')
    print(OUT/f'{stem}_comparison.png')

if __name__=='__main__':
    main()
