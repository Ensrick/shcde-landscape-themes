"""Local native-grass colour review: keep Oasis lush/bright, soften palette clash.

Existing extracted pixels only; exact size/pivot/alpha. Never installs anything.
"""
from pathlib import Path
import json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/palette_balance_r1'; OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'work/legacy_terrain/stronghold'
META=json.loads((SOURCE/'inventory.json').read_text())['sprites']
Y=np.array([.2126,.7152,.0722]); BG=(72,76,62,255)
records=[]; before=[]; after=[]
for offset in range(152):
    source_id=305+offset; target_id=457+offset
    src=SOURCE/'tile_land_macros'/f'{source_id:04d}.png'
    im=Image.open(src).convert('RGBA'); a=np.array(im); rgb=a[:,:,:3].astype(float)
    assert hashlib.sha256(im.tobytes()).hexdigest()==META[f'tile_land_macros/{source_id}']['rgba_sha256']
    lum=rgb@Y
    # Modest chroma reduction and a greener balance, preserving each pixel's
    # luma. No brightness darkening, blur, resampling or geometry changes.
    tint=np.array([-2.,0.,3.]); tint-=tint@Y
    proposed=lum[:,:,None]+.85*(rgb-lum[:,:,None])+tint
    b=a.copy(); b[:,:,:3]=np.clip(np.rint(proposed),0,255).astype('uint8')
    assert np.array_equal(a[:,:,3],b[:,:,3])
    p=OUT/'oasis'/f'{target_id:04d}.png'; p.parent.mkdir(exist_ok=True)
    Image.fromarray(b).save(p)
    mask=a[:,:,3]>250; before.append(rgb[mask]); after.append(b[:,:,:3][mask])
    records.append({'source_id':source_id,'target_id':target_id,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
        'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':list(im.size),'pivot':META[f'tile_land_macros/{source_id}']['pivot']})
old=np.concatenate(before); new=np.concatenate(after); ratio=float((new@Y).mean()/(old@Y).mean())
assert .995<ratio<1.005,'Candidate is no longer equally bright'
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def field(kind):
    out=Image.new('RGBA',(544,320),BG)
    for r,c in order(8):
        off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4))
        if kind=='old': sid=305+off; p=SOURCE/'tile_land_macros'/f'{sid:04d}.png'; meta=META[f'tile_land_macros/{sid}']
        elif kind=='new': sid=457+off; p=OUT/'oasis'/f'{sid:04d}.png'; meta=META[f'tile_land_macros/{305+off}']
        else:
            base=761 if kind=='thin' else 1193; sid=base+off
            p=ROOT/'work/landscape_tone_r7/terrain'/f'{sid:04d}.png'
            meta=META[f'tile_land_macros/{sid if kind=="thin" else 609+off}']
        im=Image.open(p).convert('RGBA'); px,py=meta['pivot']
        out.alpha_composite(im,(round(272+(c-r)*32-im.width*px),round(42+(r+c)*16-im.height*(1-py))))
    return out
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
board=Image.new('RGBA',(1120,770),BG);d=ImageDraw.Draw(board)
d.text((18,12),'Oasis grass — lush and bright, softer colour separation',font=font,fill='white')
for kind,label,x,y in (('old','Current Oasis',8,65),('new','Proposed — brightness retained',568,65),('thin','Thin Scrub — unchanged',8,410),('thick','Thick Scrub — unchanged',568,410)):
    d.text((x+10,y-23),label,font=small,fill='white');board.alpha_composite(field(kind),(x,y))
d.text((18,737),'Preview only. Original pixels, sizes and alpha retained; game lighting not simulated.',font=small,fill='white')
board.convert('RGB').save(OUT/'oasis_comparison.png')
recipe={'state':'PROPOSED','installed':False,'frames':152,'saturation':.85,'luma_preserving_tint':tint.tolist(),
        'mean_luma_before':float((old@Y).mean()),'mean_luma_after':float((new@Y).mean()),'brightness_ratio':ratio,
        'alpha_identical':True,'formula':'Y + .85*(RGB-Y) + luma-neutral [-2,0,3] tint, in sRGB','files':records}
(OUT/'oasis_recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
dest=Path.home()/'Downloads/Byzantine Palette Balance R1';dest.mkdir(exist_ok=True)
shutil.copy2(OUT/'oasis_comparison.png',dest/'oasis_comparison.png')
print(json.dumps({k:v for k,v in recipe.items() if k!='files'}))
