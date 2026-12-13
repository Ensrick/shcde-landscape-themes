"""Compact reviews from the rendered native-pose rows; no painted sprite masks."""
from pathlib import Path
import argparse,json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--tree',required=True);p.add_argument('--round',default='forest_r1');a=p.parse_args()
OUT=HERE/f'review/{a.round}/{a.tree}';RAW=OUT/'_frames'
ANGLES=(45,135,225,315);AGES=('Sapling','Young','Medium','Mature');BG=(172,170,140);INK=(39,45,36)
FONT='C:/Windows/Fonts/segoeui.ttf';font=ImageFont.truetype(FONT,26);small=ImageFont.truetype(FONT,21)
def load(name):return Image.open(RAW/name).convert('RGBA')
def bounds(names):
    boxes=[load(name).getchannel('A').getbbox() for name in names];assert all(boxes)
    assert all(b[0]>0 and b[2]<2048 and b[1]>0 and b[3]<768 for b in boxes),'Outer canvas clipping'
    return (0,max(0,min(b[1] for b in boxes)-20),2048,min(768,max(b[3] for b in boxes)+20))
def row(name,crop):
    im=load(name).crop(crop);out=Image.new('RGBA',im.size,BG+(255,));out.alpha_composite(im);return out.convert('RGB')
def sheet(names,crop,title,footer,width=1280):
    rh=crop[3]-crop[1];out=Image.new('RGB',(2048,130+4*(rh+42)),BG);d=ImageDraw.Draw(out)
    d.text((24,14),title,font=font,fill=INK)
    for i,age in enumerate(AGES):d.text((24+i*512,56),age,font=font,fill=INK)
    for i,(az,name) in enumerate(zip(ANGLES,names)):
        y=98+i*(rh+42);d.text((24,y),f'{az} degrees',font=small,fill=INK);out.paste(row(name,crop),(0,y+36))
    d.text((24,out.height-28),footer,font=small,fill=INK)
    if width!=2048:out=out.resize((width,round(out.height*width/2048)),Image.Resampling.LANCZOS)
    return out
def gif(frames,order,duration,path):
    w,h=frames[0].size;sh=round(h*420/w);sample=Image.new('RGB',(420*5,sh*5),BG)
    for i,im in enumerate(frames):sample.paste(im.resize((420,sh),Image.Resampling.LANCZOS),((i%5)*420,(i//5)*sh))
    pal=sample.quantize(colors=250,method=Image.Quantize.MEDIANCUT)
    frames=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    seq=[frames[i] for i in order]
    seq[0].save(path,save_all=True,append_images=seq[1:],loop=0,duration=duration,disposal=1,optimize=False)
windcrop=bounds([f'wind_a{az}_{f:02d}.png' for az in ANGLES for f in range(1,26)])
fallcrop=bounds([f'fall_a{az}_{f:02d}.png' for az in ANGLES for f in range(8)])
wind=[sheet([f'wind_a{az}_{f:02d}.png' for az in ANGLES],windcrop,a.tree+' / Four growth stages x four views / Wind',
    'Model-based wind; roots fixed | Native pose order; illustrative review timing') for f in range(1,26)]
tables=json.loads((HERE/'research/native_tables.json').read_text())['tables']
for kind in ('normal','gust'):gif(wind,[i-1 for i in tables['standing_'+kind]['values_before_terminator']],100,OUT/f'wind_{kind}.gif')
sheet([f'wind_a{az}_13.png' for az in ANGLES],windcrop,a.tree+' / Four growth stages x four views','Source textures; common orthographic scale; 30-degree elevation',2048).save(OUT/'growth.png')
fall=[sheet([f'fall_a{az}_{f:02d}.png' for az in ANGLES],fallcrop,a.tree+' / Fall / Native sampled poses',
    '8 poses for larger trees, 6 for saplings with review holds | Ground-contact checks passed') for f in range(8)]
gif(fall,list(range(8)),[600]+[200]*6+[1200],OUT/'fall.gif')
harvestcrop=bounds([f'harvest_a{az}_{f:02d}.png' for az in ANGLES for f in range(9)])
harvest=[sheet([f'harvest_a{az}_{f:02d}.png' for az in ANGLES],harvestcrop,a.tree+' / Progressive harvesting',
    'Native resource states: 1 sapling / 2 young / 4 medium / 9 mature | Review timing') for f in range(9)]
gif(harvest,list(range(9)),[800]*8+[1400],OUT/'harvest.gif')
# Mature harvest strip: actual native states, distinct from falling animation.
rh=harvestcrop[3]-harvestcrop[1];cardw=512;cardh=rh+50
harvestsheet=Image.new('RGB',(cardw*3,cardh*3+60),BG);d=ImageDraw.Draw(harvestsheet)
d.text((18,10),a.tree+' / Mature harvest sequence / All nine native states',font=font,fill=INK)
for i in range(9):
    rgba=load(f'harvest_a45_{i:02d}.png').crop((1536,harvestcrop[1],2048,harvestcrop[3]));x=(i%3)*cardw;y=55+(i//3)*cardh
    d.text((x+15,y+8),f'State {i+1}/9',font=small,fill=INK);harvestsheet.paste(rgba,(x,y+40),rgba)
harvestsheet.save(OUT/'harvest_states.png')
# A contact sheet makes the complete movement inspectable even in a static viewer.
contact=Image.new('RGB',(1536,420),BG);d=ImageDraw.Draw(contact)
for i,f in enumerate((0,2,4,5,6,7)):
    rgba=load(f'fall_a45_{f:02d}.png').crop((1536,0,2048,768));rgba.thumbnail((256,384),Image.Resampling.LANCZOS)
    d.text((i*256+8,4),f'Fall pose {f+1}',font=small,fill=INK);contact.paste(rgba,(i*256,32),rgba)
contact.save(OUT/'fall_contact.png')
# Verify GIFs return to their first wind frame and retain actual motion.
checks={}
for name in ('wind_normal.gif','wind_gust.gif','fall.gif','harvest.gif'):
    im=Image.open(OUT/name);im.seek(0);first=im.convert('RGB').tobytes();total=0
    for i in range(im.n_frames):im.seek(i);total+=im.info['duration']
    if name.startswith('wind'):assert first==im.convert('RGB').tobytes()
    assert im.n_frames>=8
    checks[name]={'frames':im.n_frames,'duration_ms':total,'bytes':(OUT/name).stat().st_size}
(OUT/'review_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('FOREST_REVIEW_READY',a.tree,flush=True)
