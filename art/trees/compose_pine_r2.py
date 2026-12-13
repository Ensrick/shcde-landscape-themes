"""Compose actual Cycles frames into R2 review sheets and four-view animations."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
OUT=HERE/'review/pine_r2';RAW=OUT/'_frames'
ANGLES=(45,135,225,315);AGES=('Sapling','Young','Medium','Full grown')
BG=(172,170,140);INK=(39,45,36)
FONT='C:/Windows/Fonts/segoeui.ttf'
font=ImageFont.truetype(FONT,21);small=ImageFont.truetype(FONT,17)
table=json.loads((HERE/'research/native_tables.json').read_text())['tables']

def load(name):return Image.open(RAW/name).convert('RGBA')
def bounds(names):
    boxes=[load(n).getchannel('A').getbbox() for n in names]
    assert all(boxes)
    assert all(b[0]>0 and b[2]<1536 and b[1]>0 and b[3]<512 for b in boxes),'Clipped outer frame'
    return (0,max(0,min(b[1] for b in boxes)-22),1536,min(512,max(b[3] for b in boxes)+22))
def row(name,crop):
    rgba=load(name).crop(crop);out=Image.new('RGBA',rgba.size,BG+(255,));out.alpha_composite(rgba)
    return out.convert('RGB')
def four_views(names,crop,title,footer,width=1200):
    rowh=crop[3]-crop[1];height=90+len(names)*(rowh+35)+32
    sheet=Image.new('RGB',(1536,height),BG);d=ImageDraw.Draw(sheet)
    d.text((20,10),title,font=font,fill=INK)
    for i,age in enumerate(AGES):d.text((i*384+20,48),age,font=font,fill=INK)
    for i,(az,name) in enumerate(zip(ANGLES,names)):
        y=90+i*(rowh+35);d.text((20,y),f'View {az} degrees',font=small,fill=INK)
        sheet.paste(row(name,crop),(0,y+30))
    d.text((20,height-28),footer,font=small,fill=INK)
    if width!=1536:sheet=sheet.resize((width,round(height*width/1536)),Image.Resampling.LANCZOS)
    return sheet
def gif(frames,order,durations,path):
    # Single palette from all poses avoids palette pumping across animation.
    sw,sh=frames[0].size
    sampler=Image.new('RGB',(500*5,round(sh*500/sw)*5),BG)
    for i,im in enumerate(frames[:25]):
        thumb=im.resize((500,round(sh*500/sw)),Image.Resampling.LANCZOS)
        sampler.paste(thumb,((i%5)*500,(i//5)*thumb.height))
    palette=sampler.quantize(colors=250,method=Image.Quantize.MEDIANCUT)
    pal=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    seq=[pal[i] for i in order]
    seq[0].save(path,save_all=True,append_images=seq[1:],loop=0,duration=durations,disposal=1,optimize=False)

windnames=[f'wind_a{az}_{f:02d}.png' for az in ANGLES for f in range(1,26)]
fallnames=[f'fall_a{az}_{f:02d}.png' for az in ANGLES for f in range(1,25)]
windcrop=bounds(windnames);fallcrop=bounds(fallnames)
wind=[]
for f in range(1,26):
    names=[f'wind_a{az}_{f:02d}.png' for az in ANGLES]
    wind.append(four_views(names,windcrop,'Pine 02 / R2 / Stronger wind / All growth stages and views',
        '2.4x R1 sway | 30-degree camera elevation | Review timing; not installed'))
    if f==13:four_views(names,windcrop,'Pine 02 / Four growth stages x four views','Same standing shapes and materials as R1',1536).save(OUT/'pine_growth_16_views.png')
for kind in ('normal','gust'):
    order=[v-1 for v in table['standing_'+kind]['values_before_terminator']]
    gif(wind,order,100,OUT/f'pine_wind_{kind}_all_views.gif')
fall=[]
for f in range(1,25):
    fall.append(four_views([f'fall_a{az}_{f:02d}.png' for az in ANGLES],fallcrop,
        'Pine 02 / R2 / Cut-down prototype / Same fall viewed from four sides',
        'Rooted stump | Accelerating fall and small settle | 24-pose review; native sampling pending'))
gif(fall,list(range(24)),[700]+[80]*22+[1400],OUT/'pine_fall_all_views.gif')
four_views([f'fall_a{az}_24.png' for az in ANGLES],bounds([f'fall_a{az}_24.png' for az in ANGLES]),
    'Pine 02 / Felled appearance / All growth stages x four views',
    'The original crown supports the leaning trunk at ground contact',1536).save(OUT/'pine_felled_16_views.png')

# Harvest states are first art examples, not the full native resource-frame count.
names=['fall_a45_24.png']+[f'{m}_a45.png' for m in ('log1','log2','log3','stump')]
crop=bounds(names);rh=crop[3]-crop[1]
sheet=Image.new('RGB',(1536,110+5*(rh+36)),BG);d=ImageDraw.Draw(sheet)
d.text((20,10),'Pine 02 / First felled, harvesting and stump appearances / 45-degree view',font=font,fill=INK)
for i,age in enumerate(AGES):d.text((i*384+20,49),age,font=font,fill=INK)
for i,(name,label) in enumerate(zip(names,('Felled crown','Debranched log - 60%','Shortened log - 38%','Shortened log - 20%','Rooted stump'))):
    y=85+i*(rh+36);d.text((20,y),label,font=small,fill=INK);sheet.paste(row(name,crop),(0,y+30))
d.text((20,sheet.height-27),'Exposed wood on real cut faces; logs settle independently after the crown is removed. Candidate art.',font=small,fill=INK)
sheet.save(OUT/'pine_harvest_stages.png')
if (RAW/'detail_log2.png').exists() and (RAW/'detail_stump.png').exists():
    detail=Image.new('RGB',(1280,704),BG);d=ImageDraw.Draw(detail)
    for i,(name,label) in enumerate((('detail_stump.png','Rooted stump / exposed cut face'),('detail_log2.png','Debranched source trunk / shortened log'))):
        d.text((i*640+20,10),label,font=font,fill=INK)
        rgba=load(name);detail.paste(rgba,(i*640,40),rgba)
    d.text((20,677),'Close-up geometry review; procedural cut rings remain a first pass.',font=small,fill=INK)
    detail.save(OUT/'pine_cut_details.png')
report={'raw_wind_frames':len(windnames),'raw_fall_frames':len(fallnames),'view_angles':list(ANGLES),
        'wind_crop':windcrop,'fall_crop':fallcrop,'outer_frame_clipping':False,
        'wind_preview_step_ms':100,'fall_pose_step_ms':80,'native_fall_sampled':False}
(OUT/'review_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('R2_REVIEWS_COMPOSED',flush=True)
