"""Lay out true Blender renders and the requested deterministic native-olive LUT."""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent/'review'
ROOT=BASE/('foliage_r4b' if '--stronger' in sys.argv else 'foliage_r4')
OLIVE=BASE/'foliage_r4'
BG=(172,170,140); INK=(36,42,28)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
title=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24)
trees=['pine02','cypress01','cypress03']
labels=['Pine','Broad cypress','Tall cypress']
for angle in [45,225]:
    images=[Image.open(ROOT/f'{t}_{v}_a{angle}.png').convert('RGBA') for t in trees for v in ['current','proposed']]
    boxes=[im.getchannel('A').getbbox() for im in images]
    crop=(min(b[0] for b in boxes)-12,min(b[1] for b in boxes)-12,max(b[2] for b in boxes)+12,max(b[3] for b in boxes)+12)
    w=max(225,crop[2]-crop[0]); h=crop[3]-crop[1]
    board=Image.new('RGB',(6*w,h+130),BG); d=ImageDraw.Draw(board)
    d.text((14,9),'Leaf sheen / Current vs proposed',font=title,fill=INK)
    for i,im in enumerate(images):
        x=i*w; d.text((x+12,45),labels[i//2],font=font,fill=INK)
        d.text((x+12,70),'Current' if i%2==0 else 'Proposed sheen',font=small,fill=INK)
        tile=im.crop(crop); board.paste(tile,(x+(w-tile.width)//2,97),tile)
        if i in [2,4]: d.line((x,42,x,h+111),fill=(134,135,108))
    d.text((14,h+106),'Same size, camera and wind pose. True 3D material/light changes. Preview only.',font=small,fill=INK)
    board.save(ROOT/('trees_side_by_side.png' if angle==45 else 'trees_reverse_side_by_side.png'))

names=['Tree_Chestnut-12','Tree_Chestnut-62','Tree_Chestnut-112']
labels=['Intact olive','Native frame 62 — state unverified','Native frame 112 — state unverified']
board=Image.new('RGB',(760,765),BG); d=ImageDraw.Draw(board)
d.text((18,10),'Native olive / Darker regional color treatment',font=title,fill=INK)
d.text((30,51),'Current native texture',font=font,fill=INK)
d.text((410,51),'Proposed darker olive',font=font,fill=INK)
recipe=json.loads((OLIVE/'olive_recipe.json').read_text())
for row,(name,label) in enumerate(zip(names,labels)):
    baseline=[310,524,715][row]
    for col,version in enumerate(['current','proposed']):
        im=Image.open(OLIVE/f'{name}_{version}.png').convert('RGBA')
        pivot=recipe['frames'][name]['pivot']
        pos=(round(col*380+190-pivot[0]*im.width),round(baseline-(1-pivot[1])*im.height))
        board.paste(im,pos,im)
    d.text((20,baseline+12),label,font=small,fill=INK)
d.line((380,47,380,740),fill=(134,135,108))
d.text((18,743),'RGB LUT; alpha/detail retained. Native per-tree palette variation is not simulated.',font=small,fill=INK)
board.save(ROOT/'olives_side_by_side.png')
(ROOT/'comparison_checks.json').write_text(json.dumps({'installed':False,'resized':False,
    'tree_views':[45,225],'olive_frames':[12,62,112], 'trees':'Identical model, pose, camera and pixel scale; material and lighting changed.',
    'olives':'Native source pixels with fixed RGB gain LUT; alpha unchanged.'},indent=2))
print('SIDE_BY_SIDE_READY',ROOT)
