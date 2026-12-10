"""Compose labelled 3D-render review sheets/GIFs; does not paint source textures."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
OUT=HERE/'review/pine_r1'
BG=(172,170,140)
FONT_PATH=Path('C:/Windows/Fonts/segoeui.ttf')
font=ImageFont.truetype(str(FONT_PATH),21)
small=ImageFont.truetype(str(FONT_PATH),16)
def panel(name, size=(320,360)):
    im=Image.open(OUT/name).convert('RGBA')
    im=im.resize(size,Image.Resampling.LANCZOS)
    bg=Image.new('RGBA',size,BG+(255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')

sheet=Image.new('RGB',(1280,418),BG)
d=ImageDraw.Draw(sheet)
for i,stage in enumerate(('sapling','young','medium','mature')):
    sheet.paste(panel(stage+'.png'),(i*320,40))
    d.text((i*320+15,10),stage.capitalize(),font=font,fill='#272d24')
d.text((15,398),'Pine 02 • Growth proportions at one camera scale • Candidate, not installed',font=small,fill='#272d24')
sheet.save(OUT/'pine_growth.png')
sheet=Image.new('RGB',(1280,418),BG)
d=ImageDraw.Draw(sheet)
for i,(name,label) in enumerate([('mature','Game view 45°'),('mature_az135','135°'),('mature_az225','225°'),('mature_az315','315°')]):
    sheet.paste(panel(name+'.png'),(i*320,40))
    d.text((i*320+15,10),label,font=font,fill='#272d24')
d.text((15,398),'Mature pine • Four views • Orthographic 30° elevation',font=small,fill='#272d24')
sheet.save(OUT/'pine_turnaround.png')

if (OUT/'wind_25.png').is_file():
    frames=[panel(f'wind_{i:02d}.png',(448,504)) for i in range(1,26)]
    # One palette across all poses prevents adaptive palette flicker.
    palette_sheet=Image.new('RGB',(448*5,504*5),BG)
    for i,im in enumerate(frames):palette_sheet.paste(im,((i%5)*448,(i//5)*504))
    palette=palette_sheet.quantize(colors=240,method=Image.Quantize.MEDIANCUT)
    table=json.loads((HERE/'research/native_tables.json').read_text())['tables']
    for kind in ('normal','gust'):
        seq=table['standing_'+kind]['values_before_terminator']
        composed=[]
        for index in seq:
            im=Image.new('RGB',(448,550),BG)
            im.paste(frames[index-1],(0,31))
            d=ImageDraw.Draw(im)
            d.text((12,7),'Pine • '+kind+' wind',font=small,fill='#272d24')
            d.text((12,531),'Native pose order • preview timing',font=small,fill='#272d24')
            composed.append(im.quantize(palette=palette,dither=Image.Dither.NONE))
        composed[0].save(OUT/f'pine_wind_{kind}.gif',save_all=True,append_images=composed[1:],
                         loop=0,duration=100,optimize=False,disposal=2)
    sheet=Image.new('RGB',(960,398),BG)
    d=ImageDraw.Draw(sheet)
    for i,frame in enumerate((1,13,25)):
        sheet.paste(panel(f'wind_{frame:02d}.png'),(320*i,32))
        d.text((320*i+10,7),f'Wind pose {frame}/25',font=small,fill='#272d24')
    sheet.save(OUT/'pine_wind_extremes.png')
    print('Sheets and normal/gust GIFs composed')
else:
    print('Static sheets composed; wind frames not complete')
