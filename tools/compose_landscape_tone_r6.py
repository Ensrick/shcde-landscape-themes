"""Compose unchanged R6 Blender renders and record review checks; no installation."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/landscape_tone_r6'
TREES=OUT/'trees'
names=['pine02','cypress01','cypress03']
labels=['Aleppo pine','Broad cypress','Tall cypress']
bg=(172,170,140);ink=(36,42,28)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
recipe=json.loads((TREES/'recipe.json').read_text())
assert set(recipe['sources'])==set(names),'Incomplete preview render'
checks={'resized':False,'installed':False,'tree_comparisons':{}}
for tree,entry in recipe['sources'].items():
    assert hashlib.sha256(Path(entry['source']).read_bytes()).hexdigest()==entry['source_sha256']
for angle in (45,225):
    images=[Image.open(TREES/f'{t}_{v}_a{angle}.png').convert('RGBA') for t in names for v in ['current','proposed']]
    boxes=[im.getchannel('A').getbbox() for im in images]
    crop=(min(b[0] for b in boxes)-10,min(b[1] for b in boxes)-10,max(b[2] for b in boxes)+10,max(b[3] for b in boxes)+10)
    w=max(220,crop[2]-crop[0]);h=crop[3]-crop[1]
    board=Image.new('RGB',(6*w,h+125),bg);d=ImageDraw.Draw(board)
    d.text((14,8),'Trees — current lighting / brighter lighting',font=title,fill=ink)
    for i,im in enumerate(images):
        x=i*w
        d.text((x+10,42),labels[i//2],font=font,fill=ink)
        d.text((x+10,67),'Current' if i%2==0 else 'Brighter lighting',font=small,fill=ink)
        tile=im.crop(crop);board.paste(tile,(x+(w-tile.width)//2,91),tile)
    d.text((14,h+99),'Same materials, size, pose and camera. Lights stay fixed when the view rotates. Preview only.',font=small,fill=ink)
    board.save(OUT/('trees_front_comparison.png' if angle==45 else 'trees_reverse_comparison.png'))
    for i,tree in enumerate(names):
        old,new=np.array(images[2*i]),np.array(images[2*i+1])
        opaque=(old[:,:,3]>240)&(new[:,:,3]>240)
        assert old.shape==new.shape
        alpha_difference=np.abs(old[:,:,3].astype(int)-new[:,:,3].astype(int))
        a=old[:,:,:3][opaque].astype(float)@np.array([.2126,.7152,.0722])
        b=new[:,:,:3][opaque].astype(float)@np.array([.2126,.7152,.0722])
        checks['tree_comparisons'][f'{tree}/{angle}']={'old_luma':float(a.mean()),'new_luma':float(b.mean()),
            'brightness_ratio':float(b.mean()/a.mean()),'alpha_difference_max':int(alpha_difference.max()),
            'alpha_difference_mean':float(alpha_difference.mean()),'old_bbox':boxes[2*i],'new_bbox':boxes[2*i+1]}
checks['recipes']=['tone_recipe.json','trees/recipe.json']
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
# Retain small reproducible recipes in version control; extracted native pixels stay ignored.
review=ROOT/'art/terrain/review/tone_r6';review.mkdir(parents=True,exist_ok=True)
for name in ('tone_recipe.json','checks.json'):
    (review/name).write_bytes((OUT/name).read_bytes())
(review/'tree_lighting_recipe.json').write_bytes((TREES/'recipe.json').read_bytes())
print(json.dumps(checks,indent=2))
