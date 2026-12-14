"""Deterministic tone/LUT comparisons of the installed native terrain choices.

Produces local review pixels only; never edits installed assets or package manifests.
"""
from pathlib import Path
import json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from preview_legacy_terrain import order, verify_layout

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT/'work/legacy_terrain/stronghold'
OUT = ROOT/'work/landscape_tone_r6'
OUT.mkdir(parents=True,exist_ok=True)
META = json.loads((NATIVE/'inventory.json').read_text())['sprites']
ROCK_NATIVE = ROOT/'work/legacy_terrain/crusader'
ROCK_META = json.loads((ROCK_NATIVE/'inventory.json').read_text())['sprites']
BG = (72,76,62,255)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
TITLE = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
LUMA = np.array([.2126,.7152,.0722])
THIN_GAINS = np.array([1.045,1.018,.925])
OLIVE_GAINS = [.628,.660,.644]

def original(sid):
    native,meta = (ROCK_NATIVE,ROCK_META) if sid>=1497 else (NATIVE,META)
    im = Image.open(native/'tile_land_macros'/f'{sid:04d}.png').convert('RGBA')
    assert hashlib.sha256(im.tobytes()).hexdigest()==meta[f'tile_land_macros/{sid}']['rgba_sha256']
    return im

def linear(rgb):
    return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)

def srgb(rgb):
    return np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)

def curve(rgb,gain):
    lin=linear(rgb/255.)
    return srgb(gain*lin/(1+(gain-1)*lin))*255.

def samples(base):
    return np.concatenate([np.asarray(original(i))[np.asarray(original(i))[:,:,3]>250,:3] for i in range(base,base+152)])

thin=samples(761).astype(float); thick=samples(609).astype(float)
target=(thin@LUMA).mean()*1.035
lo,hi=1.,4.
for _ in range(32):
    mid=(lo+hi)/2
    if (curve(thick,mid)@LUMA).mean()<target: lo=mid
    else: hi=mid
gain=(lo+hi)/2
rough=samples(1497).astype(float)
rough_target=float((rough@LUMA).mean())*1.30
lo,hi=1.,4.
for _ in range(32):
    mid=(lo+hi)/2
    if (curve(rough,mid)@LUMA).mean()<rough_target: lo=mid
    else: hi=mid
rough_gain=(lo+hi)/2

def corrected(im,kind):
    a=np.array(im)
    rgb=a[:,:,:3].astype(float)
    rgb=rgb*THIN_GAINS if kind=='thin' else curve(rgb,rough_gain if kind=='rough' else gain)
    a[:,:,:3]=np.clip(np.rint(rgb),0,255).astype('uint8')
    result=Image.fromarray(a)
    assert result.getchannel('A').tobytes()==im.getchannel('A').tobytes()
    return result

def patch(base,kind=None):
    ids={}
    for pattern,(r0,c0) in enumerate(((0,0),(0,4),(4,0),(4,4))):
        for k,(r,c) in enumerate(order(4)): ids[r0+r,c0+c]=base+88+pattern*16+k
    im=Image.new('RGBA',(544,320),BG)
    for (r,c),sid in sorted(ids.items(),key=lambda kv:(sum(kv[0]),kv[0][0])):
        tile=original(sid)
        if kind: tile=corrected(tile,kind)
        px,py=(ROCK_META if base>=1497 else META)[f'tile_land_macros/{sid}']['pivot']
        im.alpha_composite(tile,(round(272+(c-r)*32-tile.width*px),round(42+(r+c)*16-tile.height*(1-py))))
    return im

verify_layout()
board=Image.new('RGBA',(1120,1178),BG);d=ImageDraw.Draw(board)
d.text((20,10),'Ground tone comparison — source pixel scale',font=TITLE,fill='white')
for row,(base,kind,title) in enumerate(((761,'thin','Thin Scrub'),(609,'thick','Thick Scrub'),(1497,'rough','Rocky ground'))):
    y=54+row*360
    d.text((20,y),title+' — installed',font=FONT,fill='white')
    d.text((578,y),title+' — proposed',font=FONT,fill='white')
    board.alpha_composite(patch(base),(8,y+30));board.alpha_composite(patch(base,kind),(568,y+30))
d.text((20,1142),'Actual source frames; unchanged alpha and pivots. Game terrain shading is not simulated.',font=FONT,fill='white')
board.convert('RGB').save(OUT/'grass_comparison.png')

# Stage all 304 corrected frames so the recipe is complete and ready for review.
for base,kind,target_base in ((761,'thin',761),(609,'thick',1193),(1497,'rough',609)):
    for offset in range(152):
        dest=OUT/'terrain'/f'{target_base+offset:04d}.png';dest.parent.mkdir(parents=True,exist_ok=True)
        corrected(original(base+offset),kind).save(dest)

olive=Image.open(ROOT/'art/trees/review/foliage_r4/Tree_Chestnut-12_current.png').convert('RGBA')
olive_board=Image.new('RGB',(800,335),BG[:3]);d=ImageDraw.Draw(olive_board)
d.text((20,10),'Olive — installed / proposed modest lift',font=TITLE,fill='white')
for x,gains,label in ((42,[.546,.574,.560],'Installed darker olive'),(442,OLIVE_GAINS,'Proposed +15% brightness')):
    lut=[round(i*g) for g in gains for i in range(256)]
    im=olive.convert('RGB').point(lut).convert('RGBA');im.putalpha(olive.getchannel('A'))
    olive_board.paste(im,(x,75),im);d.text((x,48),label,font=FONT,fill='white')
d.text((20,305),'Native texture reference; in-game foliage palette varies.',font=FONT,fill='white')
olive_board.save(OUT/'olive_comparison.png')

metrics={
    'thin_current_luma':float((thin@LUMA).mean()),
    'thin_proposed_luma':float((np.clip(thin*THIN_GAINS,0,255)@LUMA).mean()),
    'thick_current_luma':float((thick@LUMA).mean()),
    'thick_proposed_luma':float((curve(thick,gain)@LUMA).mean()),
    'thick_vs_current_thin_ratio':1.035,
    'rough_current_luma':float((rough@LUMA).mean()),
    'rough_proposed_luma':float((curve(rough,rough_gain)@LUMA).mean()),
    'rough_brightness_ratio':1.30}
recipe={'preview_only':True,'thin_gains_srgb':list(THIN_GAINS),
        'thick_linear_tone_gain':gain,'thick_curve':'linear(gain*x/(1+(gain-1)*x)), converted back to sRGB',
        'olive_gains_srgb':OLIVE_GAINS,'rough_linear_tone_gain':rough_gain,
        'metrics_8bit_srgb_luma':metrics,
        'alpha_unchanged':True,'native_geometry_unchanged':True,'installed_files_modified':False}
(OUT/'tone_recipe.json').write_text(json.dumps(recipe,indent=2)+'\n')
print(json.dumps(recipe,indent=2))
