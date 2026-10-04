"""Compare fresh tree renders, verify silhouettes and measured brightness."""
from pathlib import Path
import json, hashlib, shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/palette_balance_r1'
names=('pine02','cypress01','cypress03');labels=('Aleppo pine','Broad cypress','Tall cypress')
recipe=json.loads((OUT/'trees/recipe.json').read_text())
assert set(recipe['sources'])==set(names),'Render is incomplete'
for entry in recipe['sources'].values():
    assert hashlib.sha256((ROOT/entry['source']).read_bytes()).hexdigest()==entry['source_sha256']
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
Y=np.array([.2126,.7152,.0722]);checks={'state':'PROPOSED','installed':False,'views':{}}
dest=Path.home()/'Downloads/Byzantine Palette Balance R1';dest.mkdir(exist_ok=True)
for az in (45,225):
    images=[Image.open(OUT/'trees'/f'{tree}_{version}_a{az}.png').convert('RGBA') for tree in names for version in ('current','proposed')]
    boxes=[im.getchannel('A').getbbox() for im in images]
    crop=(min(b[0] for b in boxes)-10,min(b[1] for b in boxes)-10,max(b[2] for b in boxes)+10,max(b[3] for b in boxes)+10)
    w=max(220,crop[2]-crop[0]);h=crop[3]-crop[1]
    board=Image.new('RGBA',(6*w,h+128),(172,170,140,255));d=ImageDraw.Draw(board)
    d.text((14,8),'Trees — smaller pine correction, stronger cypress correction',font=font,fill=(36,42,28))
    for i,im in enumerate(images):
        x=i*w;d.text((x+10,41),labels[i//2],font=small,fill=(36,42,28))
        d.text((x+10,65),'Current' if i%2==0 else 'Proposed',font=small,fill=(36,42,28))
        tile=im.crop(crop);board.alpha_composite(tile,(x+(w-tile.width)//2,90))
    d.text((14,h+102),'Actual 3D lighting reduction. Geometry, materials and wind pose unchanged. Not installed.',font=small,fill=(36,42,28))
    name=f'trees_a{az}_comparison.png';board.convert('RGB').save(OUT/name);shutil.copy2(OUT/name,dest/name)
    for i,tree in enumerate(names):
        a,b=(np.array(im) for im in images[2*i:2*i+2])
        assert a.shape==b.shape and np.array_equal(a[:,:,3],b[:,:,3]),'Silhouette changed'
        mask=a[:,:,3]>240;old=a[:,:,:3][mask]@Y;new=b[:,:,:3][mask]@Y
        ratio=float(new.mean()/old.mean());contrast=float((new.std()/new.mean())/(old.std()/old.mean()))
        assert .80<ratio<.995,'Brightness adjustment outside modest review range'
        assert contrast>.95,'Foliage contrast lost'
        checks['views'][f'{tree}/{az}']={'old_luma':float(old.mean()),'new_luma':float(new.mean()),'brightness_ratio':ratio,'normalized_contrast_ratio':contrast,'alpha_identical':True}
    assert checks['views'][f'pine02/{az}']['brightness_ratio']>checks['views'][f'cypress01/{az}']['brightness_ratio']
(OUT/'tree_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2))
