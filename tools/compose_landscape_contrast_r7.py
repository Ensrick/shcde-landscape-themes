"""Compose R7 versus approved R6 and verify brightness/silhouette preservation."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'work/landscape_tone_r6'
OUT=ROOT/'work/landscape_tone_r7'
names=['pine02','cypress01','cypress03']
labels=['Aleppo pine','Broad cypress','Tall cypress']
bg=(172,170,140);ink=(36,42,28)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
recipe=json.loads((OUT/'trees/recipe.json').read_text())
baseline=json.loads((BASE/'trees/recipe.json').read_text())
assert set(recipe['sources'])==set(names),'Incomplete contrast render'
for tree,entry in recipe['sources'].items():
    assert hashlib.sha256(Path(entry['source']).read_bytes()).hexdigest()==entry['source_sha256']
    assert entry['source_sha256']==baseline['sources'][tree]['source_sha256']
    assert entry['material_sha256_unchanged']==baseline['sources'][tree]['material_sha256_unchanged']
checks={'preview_only':True,'resized':False,'baseline':'approved R6 brightness','views':{}}
for angle in (45,225):
    images=[Image.open(folder/'trees'/f'{tree}_proposed_a{angle}.png').convert('RGBA')
            for tree in names for folder in (BASE,OUT)]
    boxes=[im.getchannel('A').getbbox() for im in images]
    crop=(min(b[0] for b in boxes)-10,min(b[1] for b in boxes)-10,max(b[2] for b in boxes)+10,max(b[3] for b in boxes)+10)
    w=max(220,crop[2]-crop[0]);h=crop[3]-crop[1]
    board=Image.new('RGB',(6*w,h+125),bg);d=ImageDraw.Draw(board)
    d.text((14,8),'Trees — approved brightness / deeper foliage contrast',font=title,fill=ink)
    for i,im in enumerate(images):
        x=i*w
        d.text((x+10,42),labels[i//2],font=font,fill=ink)
        d.text((x+10,67),'Approved brightness' if i%2==0 else 'Contrast refinement',font=small,fill=ink)
        tile=im.crop(crop);board.paste(tile,(x+(w-tile.width)//2,91),tile)
    d.text((14,h+99),'Actual 3D lighting changes. Same materials, pose, size and alpha. Preview only.',font=small,fill=ink)
    board.save(OUT/('trees_front_comparison.png' if angle==45 else 'trees_reverse_comparison.png'))
    for i,tree in enumerate(names):
        old,new=np.array(images[2*i]),np.array(images[2*i+1])
        assert old.shape==new.shape and np.array_equal(old[:,:,3],new[:,:,3])
        opaque=old[:,:,3]>240
        a=old[:,:,:3][opaque].astype(float)@np.array([.2126,.7152,.0722])
        b=new[:,:,:3][opaque].astype(float)@np.array([.2126,.7152,.0722])
        brightness=float(b.mean()/a.mean())
        contrast=float((b.std()/b.mean())/(a.std()/a.mean()))
        checks['views'][f'{tree}/{angle}']={'old_mean':float(a.mean()),'new_mean':float(b.mean()),
            'brightness_ratio':brightness,'normalized_contrast_ratio':contrast,'alpha_identical':True}
        assert .95<brightness<1.05,(tree,angle,'brightness changed too far',brightness)
        assert contrast>1.04,(tree,angle,'not enough contrast change',contrast)
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
review=ROOT/'art/terrain/review/contrast_r7';review.mkdir(parents=True,exist_ok=True)
for source,name in ((OUT/'grass_recipe.json','grass_recipe.json'),(OUT/'trees/recipe.json','tree_lighting_recipe.json'),(OUT/'checks.json','checks.json')):
    (review/name).write_bytes(source.read_bytes())
print(json.dumps(checks,indent=2))
