"""Lay out unretouched Blender renders for material review at native scale."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent / 'review/foliage_r3'
names = [f'{tree}_{version}' for tree in ('pine02', 'cypress01') for version in ('installed', 'candidate')]
frames = {name: Image.open(root/f'{name}.png').convert('RGBA') for name in names}
boxes = [im.getchannel('A').getbbox() for im in frames.values()]
crop = (min(b[0] for b in boxes)-16, min(b[1] for b in boxes)-16,
        max(b[2] for b in boxes)+16, max(b[3] for b in boxes)+16)
w, h = crop[2]-crop[0], crop[3]-crop[1]
canvas = Image.new('RGB', (max(w, 195)*4, h+110), (172, 170, 140))
d = ImageDraw.Draw(canvas)
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 18)
d.text((14, 8), 'Leaf materials: original render / candidate render', font=font, fill=(36, 42, 28))
for i, name in enumerate(names):
    x = max(w, 195)*i
    d.text((x+12, 39), name.replace('_', ' '), font=font, fill=(36, 42, 28))
    im = frames[name].crop(crop)
    canvas.paste(im, (x+(max(w, 195)-w)//2, 70), im)
d.text((14, h+79), 'Same geometry, wind pose, camera, light and render scale. Candidate is not installed.', font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 14), fill=(36, 42, 28))
canvas.save(root/'comparison.png')
(root/'comparison.json').write_text(json.dumps({'images': names, 'crop': crop, 'resized': False, 'candidate_installed': False}, indent=2))
print(root/'comparison.png')

scale_names = ['pine02_candidate', 'pine02_candidate_120', 'pine02_candidate_130']
if all((root/f'{name}.png').exists() for name in scale_names):
    samples = [Image.open(root/f'{name}.png').convert('RGBA') for name in scale_names]
    boxes = [im.getchannel('A').getbbox() for im in samples]
    crop = (min(b[0] for b in boxes)-18, min(b[1] for b in boxes)-18,
            max(b[2] for b in boxes)+18, max(b[3] for b in boxes)+18)
    width, height = max(210, crop[2]-crop[0]), crop[3]-crop[1]
    board = Image.new('RGB', (width*3, height+114), (172, 170, 140))
    draw = ImageDraw.Draw(board)
    draw.text((12, 10), 'Pine size options / all use the brighter leaf material', font=font, fill=(36, 42, 28))
    for i, (im, label) in enumerate(zip(samples, ('Current size', '20% larger', '30% larger'))):
        draw.text((i*width+12, 44), label, font=font, fill=(36, 42, 28))
        tile = im.crop(crop)
        board.paste(tile, (i*width+(width-tile.width)//2, 76), tile)
    draw.text((12, height+84), 'Same camera and ground anchor; size changed on the 3D model. Preview only.',
              font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 14), fill=(36, 42, 28))
    board.save(root/'pine_scale_comparison.png')
    (root/'pine_scale_comparison.json').write_text(json.dumps({'source': 'pine02', 'scale_options': [1, 1.2, 1.3],
        'scale_changes': 'mature_ROOT_GROUND uniform XYZ scale about the fixed ground anchor', 'resized_images': False,
        'all_have_candidate_material': True, 'installed': False}, indent=2))
    print(root/'pine_scale_comparison.png')
