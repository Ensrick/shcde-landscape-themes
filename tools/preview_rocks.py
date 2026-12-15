"""Offline native rock comparison. Requires both full terrain extractions.

No tint, recoloring or runtime replacement. Groups and IDs remain explicit so
impassable rock pieces cannot be confused with quarry deposits or generic soil.
"""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/legacy_terrain'
BG=(42,45,43,255)
TITLE=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',26)
FONT=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22)
SMALL=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
INVENTORIES={g:json.loads((OUT/g/'inventory.json').read_text())['sprites'] for g in ('crusader','stronghold')}

def row(canvas,game,group,ids,x,baseline,scale=2,step=116):
    draw=ImageDraw.Draw(canvas)
    for k,sid in enumerate(ids):
        src=Image.open(OUT/game/group/f'{sid:04}.png').convert('RGBA')
        im=src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.NEAREST)
        # Each extracted tile is isolated, not a claim about a connected cliff layout.
        canvas.alpha_composite(im,(x+k*step,baseline-im.height))
        draw.text((x+k*step,baseline+7),str(sid),font=SMALL,fill=(180,190,181))

def comparison_report():
    result={}
    for group in ('tile_rocks8','tile_land3','tile_cliffs','tile_land_and_stones','rock_chips'):
        a={k:v for k,v in INVENTORIES['crusader'].items() if k.startswith(group+'/')}
        b={k:v for k,v in INVENTORIES['stronghold'].items() if k.startswith(group+'/')}
        shared=sorted(a.keys()&b.keys(),key=lambda k:int(k.split('/')[1]))
        anchor_mismatch=[]
        for key in shared:
            if max(abs(a[key]['size'][i]*a[key]['pivot'][i]-b[key]['size'][i]*b[key]['pivot'][i]) for i in (0,1))>=.001:
                anchor_mismatch.append(key)
        result[group]={'crusader_count':len(a),'stronghold_count':len(b),'shared_ids':len(shared),
            'same_dimensions':sum(a[k]['size']==b[k]['size'] for k in shared),
            'same_ground_anchor':len(shared)-len(anchor_mismatch),
            'anchor_mismatch_ids':anchor_mismatch,
            'crusader_only_ids':sorted(int(k.split('/')[1]) for k in a.keys()-b.keys()),
            'full_runtime_mapping_verified':False}
    return result

def main():
    canvas=Image.new('RGBA',(1340,1010),BG);d=ImageDraw.Draw(canvas)
    d.text((26,16),'Rock terrain comparison | original artwork',font=TITLE,fill='white')
    for x,game,label in ((26,'crusader','Current Crusader DE: warm sandstone'),(698,'stronghold','SH1 DE alternative: grey craggy rock')):
        d.text((x,72),label,font=FONT,fill=(235,226,197))
        d.text((x,119),'Rock-brush pieces and boulders',font=SMALL,fill='white')
        row(canvas,game,'tile_rocks8',[1,2,5,9,529,537],x,312,scale=1.5,step=103)
        d.text((x,382),'Cliff-face strips (native pieces shown separately)',font=SMALL,fill='white')
        row(canvas,game,'tile_cliffs',[1,2,3,9,17,25],x,930,scale=1.5,step=103)
    d.text((26,980),'Same scale on both sides, unchanged colors. Offline art review; no replacements installed.',font=SMALL,fill=(195,200,192))
    canvas.convert('RGB').save(OUT/'rock_terrain_comparison.png')

    extras=Image.new('RGBA',(1340,630),BG);d=ImageDraw.Draw(extras)
    d.text((26,16),'Separate rock objects | decorative crags and quarry stone',font=TITLE,fill='white')
    for x,game,label in ((26,'crusader','Crusader DE'),(698,'stronghold','Stronghold 1 DE')):
        d.text((x,68),label,font=FONT,fill=(235,226,197))
        d.text((x,110),'Decorative grey crags (already present in Crusader)',font=SMALL,fill='white')
        row(extras,game,'tile_land3',[1,2,3,5,7],x,306,scale=1.75,step=123)
        d.text((x,376),'Quarry-stone artwork (separate from rock terrain)',font=SMALL,fill='white')
        row(extras,game,'tile_land3',[33,41,49,65,73],x,540,scale=1.75,step=123)
    d.text((26,595),'Existing plan keeps quarry deposits unchanged. These samples are reference, not an approved replacement.',font=SMALL,fill=(195,200,192))
    extras.convert('RGB').save(OUT/'rock_objects_comparison.png')
    report={'status':'preview_only_not_selected_not_installed','groups':comparison_report(),
        'preview_ids':{'tile_rocks8':[1,2,5,9,529,537],'tile_cliffs':[1,2,3,9,17,25],
                       'tile_land3_crags':[1,2,3,5,7],'tile_land3_stone':[33,41,49,65,73]},
        'note':'Shared IDs and anchors do not establish matching native runtime roles or connected-edge behavior.'}
    (OUT/'rock_findings.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(OUT/'rock_terrain_comparison.png')
    print(OUT/'rock_objects_comparison.png')

if __name__=='__main__':
    main()
