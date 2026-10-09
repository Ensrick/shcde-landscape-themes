"""Composite frozen diagnostic renders; preserve pixels, no AI/post-art edits."""
from pathlib import Path
import json,hashlib,shutil
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'work/wolf_demo_fit_r1';OUT=BASE/'render_wolf_retarget_r4'
DEST=Path.home()/'Downloads/Byzantine Wolf Demo Fit R1';DEST.mkdir(exist_ok=True)
inputs=[ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',ROOT/'assets_src/wolf_demo_r1/T_Wolf.png',ROOT/'assets_src/animals_quaternius/Wolf.fbx',Path(__file__),ROOT/'tools/render_wolf_fit_r4.py']
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
m=json.loads((OUT/'manifest.json').read_text());pilot=json.loads((OUT/'pilot.json').read_text());font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18);bg=(94,103,79)
rows=m['frames'];outputs=[]
def tile(row,size):
    return Image.open(ROOT/row['image']).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
board=Image.new('RGB',(1200,350),bg);draw=ImageDraw.Draw(board);draw.text((12,8),'Realistic wolf + Quaternius motion — R4 proposal, not installed',font=font,fill='white')
for i,az in enumerate((45,135,225,315)):
    row=next(q for q in (rows if az in (45,225) else pilot['frames']) if q['clip']=='Idle' and q['azimuth']==az and q['phase']==0)
    im=tile(row,300);board.paste(im,(i*300,30),im);draw.text((i*300+12,323),f'View {az}°',font=font,fill='white')
board.save(DEST/'wolf_four_views.png');outputs.append('wolf_four_views.png')
for clip in ('Idle','Walk','Gallop','Attack','Eating','Death'):
    groups=[[q for q in rows if q['clip']==clip and q['azimuth']==az] for az in (45,225)];frames=[]
    assert len(groups[0])==len(groups[1])
    for left,right in zip(*groups):
        im=Image.new('RGB',(900,485),bg);draw=ImageDraw.Draw(im);draw.text((10,6),f'{clip}: complete Quaternius clip, original timing / R4',font=font,fill='white')
        for x,row in zip((0,450),(left,right)):
            img=tile(row,450);im.paste(img,(x,30),img)
        frames.append(im)
    # Preserve total source interval, with one final hold matching a source frame.
    ms=groups[0][0]['duration']*1000/(len(frames)-1);delays=[round((i+1)*ms/10)*10-round(i*ms/10)*10 for i in range(len(frames))]
    name=clip.lower()+'_two_views.gif';frames[0].save(DEST/name,save_all=True,append_images=frames[1:],duration=delays,loop=0,disposal=2);outputs.append(name)
    strip=Image.new('RGB',(1440,285),bg);draw=ImageDraw.Draw(strip)
    for k in range(6):
        row=groups[0][round(k*(len(groups[0])-1)/5)];im=tile(row,240);strip.paste(im,(k*240,30),im);draw.text((k*240+5,5),f'{clip} f{row["frame"]:.1f}',font=font,fill='white')
    name=clip.lower()+'_phases.png';strip.save(DEST/name);outputs.append(name)
native=Image.new('RGB',(620,240),bg);draw=ImageDraw.Draw(native);draw.text((10,7),'Same provisional native scale: 45.25 pixels/metre',font=font,fill='white')
qimg=Image.open(ROOT/'work/animals_r1/review/wolf_idle_a45_000.png').convert('RGBA').resize((round(4.5*45.25),)*2,Image.Resampling.LANCZOS)
rimg=tile(next(q for q in rows if q['clip']=='Idle' and q['azimuth']==45 and q['phase']==0),round(2.3*45.25))
native.paste(qimg,(45,25),qimg);native.paste(rimg,(380,70),rimg);draw.text((25,213),'Original Quaternius',font=font,fill='white');draw.text((325,213),'Demo model / same motion',font=font,fill='white');native.save(DEST/'wolf_native_scale.png');outputs.append('wolf_native_scale.png')
scene=BASE/'wolf_retarget_r4.blend';shutil.copyfile(scene,DEST/scene.name)
scene_hash=hashlib.sha256(scene.read_bytes()).hexdigest();assert scene_hash==hashlib.sha256((DEST/scene.name).read_bytes()).hexdigest()
receipt={'status':'PROPOSED, no author approval or game install','provenance':gate,'scene_sha256':scene_hash,
    'outputs':{name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in outputs},
    'review_frames':len(rows),'native_scale_provisional':True,'render_receipt_sha256':hashlib.sha256((OUT/'manifest.json').read_bytes()).hexdigest()}
(ROOT/'art/animals/wolf_demo_fit_r1/preview.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps(receipt,indent=2))
