"""Stronger olive-only LUT preview; preserve the previous side-by-side files."""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'review/foliage_r4'
OUT = ROOT/'review/olive_r5'
OUT.mkdir(parents=True, exist_ok=True)
reference = json.loads((SOURCE/'olive_recipe.json').read_text())
first = tuple(reference['rgb_gains_srgb'])
gains = tuple(round(v*.70, 6) for v in first)
lut = [round(i*g) for g in gains for i in range(256)]
names = ['Tree_Chestnut-12', 'Tree_Chestnut-62', 'Tree_Chestnut-112']
labels = ['Intact olive', 'Native frame 62 — state unverified', 'Native frame 112 — state unverified']
background = (172, 170, 140); ink = (36, 42, 28)
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 19)
small = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
title = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 25)
width = 360
board = Image.new('RGB', (width*3, 780), background)
d = ImageDraw.Draw(board)
d.text((18,10), 'Olive tree only / Stronger darkening preview', font=title, fill=ink)
for col, label in enumerate(['Original', 'First adjustment', 'Much darker']):
    d.text((col*width+18, 54), label, font=font, fill=ink)
for row, (name,label) in enumerate(zip(names,labels)):
    current = Image.open(SOURCE/f'{name}_current.png').convert('RGBA')
    assert hashlib.sha256(current.tobytes()).hexdigest() == reference['frames'][name]['source_pixels_sha256']
    previous = Image.open(SOURCE/f'{name}_proposed.png').convert('RGBA')
    candidate = current.convert('RGB').point(lut).convert('RGBA')
    candidate.putalpha(current.getchannel('A'))
    assert candidate.getchannel('A').tobytes() == current.getchannel('A').tobytes()
    assert candidate.size == current.size
    candidate.save(OUT/f'{name}_darker.png')
    baseline = [316,534,726][row]
    pivot = reference['frames'][name]['pivot']
    for col, im in enumerate([current,previous,candidate]):
        pos = (round(col*width+width/2-pivot[0]*im.width), round(baseline-(1-pivot[1])*im.height))
        board.paste(im,pos,im)
    d.text((18,baseline+10),label,font=small,fill=ink)
for x in [width,width*2]: d.line((x,48,x,749),fill=(134,135,108))
d.text((18,756),'Preview only. Same native pixels, size and alpha; olive LUT only. Pine/cypress previews unchanged.',font=small,fill=ink)
board.save(OUT/'olive_darker_comparison.png')
# Publish a separate, compact correction; do not ask the author to judge an
# unverified growth/harvest state. All three columns use the same intact frame.
intact = board.crop((0,0,width*3,348))
intact_board = Image.new('RGB',(width*3,377),background)
intact_board.paste(intact,(0,0))
ImageDraw.Draw(intact_board).text((18,353),'Intact olive only. Original / first adjustment / much darker. Preview only; not installed.',font=small,fill=ink)
intact_board.save(OUT/'olive_intact_darker_comparison.png')
(OUT/'recipe.json').write_text(json.dumps({'installed':False, 'only_group':'Tree_Chestnut / GM31',
    'source_recipe':'../foliage_r4/olive_recipe.json', 'rgb_gains_srgb':gains,
    'first_adjustment_gains':first, 'relative_to_first':.70,
    'alpha_unchanged':True,'resized':False,'frames':names,
    'frame_states':'Only frame 12 used for the intact-tree review. Frames 62 and 112 have no verified growth/harvest semantics.',
    'note':'Native texture reference. Per-tree runtime foliage tint variants not simulated.'},indent=2))
print('OLIVE_DARKER_PREVIEW_READY', OUT/'olive_darker_comparison.png')
