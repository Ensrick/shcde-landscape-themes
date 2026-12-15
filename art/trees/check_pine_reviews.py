"""Check review files and make a compact animation contact sheet for visual QA."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'review/pine_r2';RAW=OUT/'_frames'
report={}
for name in ('pine_wind_normal_all_views.gif','pine_wind_gust_all_views.gif','pine_fall_all_views.gif'):
    im=Image.open(OUT/name);frames=[];duration=0
    for i in range(im.n_frames):
        im.seek(i);duration+=im.info.get('duration',0);frames.append(im.convert('RGB').copy())
    assert len(frames)>10 and im.info.get('loop')==0
    if 'wind' in name:assert frames[0].tobytes()==frames[-1].tobytes(),'Wind loop does not return to starting pose'
    report[name]={'frames_after_hold_coalescing':len(frames),'duration_ms':duration,'size':im.size,'bytes':(OUT/name).stat().st_size}
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
bg=(172,170,140);sheet=Image.new('RGB',(1536,1440),bg);d=ImageDraw.Draw(sheet)
poses=(1,8,13,17,20,24)
for r,az in enumerate((45,135,225,315)):
    for c,f in enumerate(poses):
        # Mature-age cell, same crop and scale through the entire fall.
        rgba=Image.open(RAW/f'fall_a{az}_{f:02d}.png').convert('RGBA').crop((1152,40,1536,450))
        rgba.thumbnail((256,300),Image.Resampling.LANCZOS)
        x,y=c*256,r*360
        d.text((x+8,y+8),f'{az} degrees / pose {f}',font=font,fill=(39,45,36))
        sheet.paste(rgba,(x,y+35),rgba)
sheet.save(RAW/'qa_fall_contact.png')
(OUT/'gif_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('REVIEW_CHECKS_PASS',json.dumps(report),flush=True)
