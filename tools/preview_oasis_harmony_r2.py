"""Richer green Oasis with warm highlights; local native pixel treatment only."""
from pathlib import Path
import json,hashlib,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/oasis_harmony_r2'; OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'work/legacy_terrain/stronghold'
META=json.loads((SOURCE/'inventory.json').read_text())['sprites']
Y=np.array([.2126,.7152,.0722]);BG=(72,76,62,255)
green=np.array([-7.,3.,-2.]);green-=green@Y
warm=np.array([12.,8.,1.])
records=[];before=[];after=[]
for off in range(152):
    sid=305+off;tid=457+off;src=SOURCE/'tile_land_macros'/f'{sid:04d}.png'
    im=Image.open(src).convert('RGBA');a=np.array(im);rgb=a[:,:,:3].astype(float)
    assert hashlib.sha256(im.tobytes()).hexdigest()==META[f'tile_land_macros/{sid}']['rgba_sha256']
    lum=rgb@Y
    foliage=np.clip((rgb[:,:,1]-rgb[:,:,2])/40,0,1)*np.clip((rgb[:,:,1]-rgb[:,:,0]+25)/40,0,1)
    sunlight=np.clip((lum-90)/80,0,1);sunlight=sunlight*sunlight*(3-2*sunlight)
    # Restore original chroma, slightly strengthen it, then separate rich green
    # shaded foliage from warm sunlit blade tips. Do not apply a pale grey veil.
    proposed=lum[:,:,None]+1.05*(rgb-lum[:,:,None])+foliage[:,:,None]*green+sunlight[:,:,None]*warm
    b=a.copy();b[:,:,:3]=np.clip(np.rint(proposed),0,255).astype('uint8')
    assert np.array_equal(a[:,:,3],b[:,:,3])
    p=OUT/'oasis'/f'{tid:04d}.png';p.parent.mkdir(exist_ok=True);Image.fromarray(b).save(p)
    mask=a[:,:,3]>250;before.append(rgb[mask]);after.append(b[:,:,:3][mask])
    records.append({'source_id':sid,'target_id':tid,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
        'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':list(im.size),'pivot':META[f'tile_land_macros/{sid}']['pivot']})
old=np.concatenate(before);new=np.concatenate(after);old_y=old@Y;new_y=new@Y
chroma=lambda a:np.linalg.norm(a-(a@Y)[:,None],axis=1).mean()
brightness=float(new_y.mean()/old_y.mean());chroma_ratio=float(chroma(new)/chroma(old))
assert 1.0<brightness<1.08,'Brightness change outside subtle sunlit range'
assert chroma_ratio>1.0,'Rich source colour was lost'
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def field(kind):
    out=Image.new('RGBA',(544,320),BG)
    for r,c in order(8):
        off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4))
        if kind=='old':sid=305+off;p=SOURCE/'tile_land_macros'/f'{sid:04d}.png';source_id=sid
        elif kind in ('r1','r2'):
            sid=457+off;path=ROOT/'work/palette_balance_r1' if kind=='r1' else OUT
            p=path/'oasis'/f'{sid:04d}.png';source_id=305+off
        else:
            sid=(761 if kind=='thin' else 1193)+off
            p=ROOT/'work/landscape_tone_r7/terrain'/f'{sid:04d}.png'
            source_id=sid if kind=='thin' else 609+off
        im=Image.open(p).convert('RGBA');px,py=META[f'tile_land_macros/{source_id}']['pivot']
        out.alpha_composite(im,(round(272+(c-r)*32-im.width*px),round(42+(r+c)*16-im.height*(1-py))))
    return out
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
board=Image.new('RGBA',(1680,770),BG);d=ImageDraw.Draw(board)
d.text((18,12),'Oasis grass — rich green foliage, warm sunlit highlights',font=font,fill='white')
for kind,label,x,y in (('old','Current Oasis',8,65),('r1','Previous — rejected desaturation',568,65),('r2','New — lush green, sunsoaked',1128,65),('thin','Thin Scrub — unchanged',288,410),('thick','Thick Scrub — unchanged',848,410)):
    d.text((x+10,y-23),label,font=small,fill='white');board.alpha_composite(field(kind),(x,y))
d.text((18,737),'PROPOSED — unchanged alpha, dimensions, texture detail and pivots. Not installed.',font=small,fill='white')
board.convert('RGB').save(OUT/'oasis_sunsoaked_comparison.png')
recipe={'state':'PROPOSED','installed':False,'frames':152,'saturation':1.05,'foliage_tint_luma_neutral':green.tolist(),
    'highlight_warm_tint':warm.tolist(),'highlight_weight':'smoothstep(clamp((Y-90)/80))',
    'foliage_weight':'clamp((G-B)/40)*clamp((G-R+25)/40)',
    'mean_luma_before':float(old_y.mean()),'mean_luma_after':float(new_y.mean()),'brightness_ratio':brightness,
    'mean_chroma_ratio':chroma_ratio,'alpha_identical':True,'files':records}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
dest=Path.home()/'Downloads/Byzantine Oasis Sunsoaked R2';dest.mkdir(exist_ok=True)
shutil.copy2(OUT/'oasis_sunsoaked_comparison.png',dest/'oasis_sunsoaked_comparison.png')
print(json.dumps({k:v for k,v in recipe.items() if k!='files'}))
