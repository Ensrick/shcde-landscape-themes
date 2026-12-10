"""Review grass saturation/contrast relative to approved R6. No installation."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from preview_legacy_terrain import order

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'work/landscape_tone_r6'
OUT=ROOT/'work/landscape_tone_r7'
OUT.mkdir(parents=True,exist_ok=True)
META=json.loads((ROOT/'work/legacy_terrain/stronghold/inventory.json').read_text())['sprites']
LUMA=np.array([.2126,.7152,.0722])
SATURATION=.86
CONTRAST=1.14
BG=(72,76,62,255)
TITLE=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
FONT=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
records={}
for name,base in (('Thin Scrub',761),('Thick Scrub',1193)):
    frames=[np.array(Image.open(BASE/'terrain'/f'{i:04d}.png').convert('RGBA')) for i in range(base,base+152)]
    opaque=np.concatenate([a[a[:,:,3]>250,:3] for a in frames]).astype(float)
    mean=float((opaque@LUMA).mean())
    result=[]
    files=[]
    for offset,a in enumerate(frames):
        rgb=a[:,:,:3].astype(float);lum=rgb@LUMA
        # Keep the R6 mean as the pivot. Saturation changes preserve luma;
        # contrast expands light/shade around that pivot, not around middle grey.
        desaturated=lum[:,:,None]+SATURATION*(rgb-lum[:,:,None])
        proposed=desaturated+(CONTRAST-1)*(lum[:,:,None]-mean)
        new=a.copy();new[:,:,:3]=np.clip(np.rint(proposed),0,255).astype('uint8')
        assert np.array_equal(new[:,:,3],a[:,:,3])
        p=OUT/'terrain'/f'{base+offset:04d}.png';p.parent.mkdir(parents=True,exist_ok=True)
        Image.fromarray(new).save(p);result.append(new)
        src=BASE/'terrain'/p.name
        files.append({'id':base+offset,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
                      'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    target=np.concatenate([a[a[:,:,3]>250,:3] for a in result]).astype(float)
    old_y=opaque@LUMA;new_y=target@LUMA
    records[name]={'target_first':base,'frames':152,'mean_luma_before':mean,'mean_luma_after':float(new_y.mean()),
        'luma_std_before':float(old_y.std()),'luma_std_after':float(new_y.std()),
        'mean_brightness_ratio':float(new_y.mean()/mean),'luma_contrast_ratio':float(new_y.std()/old_y.std()),
        'output_channel_extremes_fraction':float(((target==0)|(target==255)).mean()),'files':files}
    assert abs(new_y.mean()/mean-1)<.005,'Grass lost approved brightness'
    assert 1.10<new_y.std()/old_y.std()<1.16,'Grass contrast outside small adjustment'

def patch(base,path):
    ids={}
    for pattern,(r0,c0) in enumerate(((0,0),(0,4),(4,0),(4,4))):
        for k,(r,c) in enumerate(order(4)):ids[r0+r,c0+c]=base+88+pattern*16+k
    image=Image.new('RGBA',(544,320),BG)
    for (r,c),sid in sorted(ids.items(),key=lambda kv:(sum(kv[0]),kv[0][0])):
        tile=Image.open(path/'terrain'/f'{sid:04d}.png').convert('RGBA')
        source_id=sid if base==761 else sid-1193+609
        px,py=META[f'tile_land_macros/{source_id}']['pivot']
        image.alpha_composite(tile,(round(272+(c-r)*32-tile.width*px),round(42+(r+c)*16-tile.height*(1-py))))
    return image

board=Image.new('RGBA',(1120,818),BG);d=ImageDraw.Draw(board)
d.text((20,10),'Grass — approved brightness / lower saturation + contrast',font=TITLE,fill='white')
for row,(base,title) in enumerate(((761,'Thin Scrub'),(1193,'Thick Scrub'))):
    y=54+row*360
    d.text((20,y),title+' — approved brightness',font=FONT,fill='white')
    d.text((578,y),title+' — contrast refinement',font=FONT,fill='white')
    board.alpha_composite(patch(base,BASE),(8,y+30));board.alpha_composite(patch(base,OUT),(568,y+30))
d.text((20,782),'Brightness retained. Rocky ground and olive treatment stay as approved. Preview only.',font=FONT,fill='white')
board.convert('RGB').save(OUT/'grass_contrast_comparison.png')
recipe={'preview_only':True,'source_round':'approved R6','saturation':SATURATION,'contrast':CONTRAST,
    'formula':'Y + saturation*(RGB-Y) + (contrast-1)*(Y-family_mean_Y), in sRGB; alpha unchanged',
    'scope':'Thin and Thick Scrub only; rocky earth, green Oasis and olives unchanged','families':records}
(OUT/'grass_recipe.json').write_text(json.dumps(recipe,indent=2)+'\n')
print(json.dumps({name:{k:v for k,v in record.items() if k!='files'} for name,record in records.items()},indent=2))
