"""Composite registered source reviews; no geometry, rig, keys or image editing."""
from pathlib import Path
import json, hashlib
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/animals_r1/review'
DEST=Path.home()/'Downloads/Byzantine Animals R1'
DEST.mkdir(parents=True,exist_ok=True)
manifest=json.loads((OUT/'manifest.json').read_text())
inputs=[ROOT/'tools/render_animals_review_r1.py',Path(__file__).resolve()]+[
    ROOT/f'assets_src/animals_quaternius/{n}.fbx' for n in ('Deer','Stag','Wolf')]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
bg=(94,103,79)

def tile(row,size=300):
    im=Image.open(ROOT/row['image']).convert('RGBA')
    im=im.resize((size,size),Image.Resampling.LANCZOS)
    base=Image.new('RGBA',im.size,bg+(255,));base.alpha_composite(im)
    return base.convert('RGB')

frames=manifest['frames']
board=Image.new('RGB',(1200,960),bg);d=ImageDraw.Draw(board)
d.text((16,10),'Quaternius source animals — unchanged geometry and animation, proposed scale/light',font=font,fill='white')
for r,species in enumerate(('deer','stag','wolf')):
    for c,az in enumerate((45,135,225,315)):
        row=next(q for q in frames if q['species']==species and q['clip']=='Idle' and q['azimuth']==(az if az in (45,225) else 45) and q['phase']==0)
        # The corrected four-view pilot contains the additional idle azimuths.
        if az not in (45,225):row=dict(row,image=f'work/animals_r1/review/{species}_idle_a{az}_000.png')
        board.paste(tile(row),(c*300,40+r*300))
        d.text((c*300+10,50+r*300),f'{species.title()} / {az}°',font=font,fill='white')
board.save(DEST/'animals_four_views.png')

outputs=['animals_four_views.png']
for clip in ('Idle','Walk','Gallop','Eating','Death','Attack'):
    specieses=('wolf',) if clip=='Attack' else ('deer','stag','wolf')
    groups={(sp,az):[q for q in frames if q['species']==sp and q['clip']==clip and q['azimuth']==az] for sp in specieses for az in (45,225)}
    duration=max(q['duration'] for g in groups.values() for q in g)
    count=max(len(g) for g in groups.values())
    images=[]
    for i in range(count):
        canvas=Image.new('RGB',(600,40+300*len(specieses)),bg);draw=ImageDraw.Draw(canvas)
        draw.text((10,8),f'{clip}: complete source clips, source timing',font=font,fill='white')
        for r,sp in enumerate(specieses):
            for c,az in enumerate((45,225)):
                group=groups[sp,az];own_duration=group[0]['duration']
                t=duration*i/max(1,count-1)
                phase=min(len(group)-1,round(min(1,t/own_duration)*(len(group)-1)))
                canvas.paste(tile(group[phase]),(c*300,40+r*300))
                draw.text((c*300+8,48+r*300),f'{sp.title()} / {az}° / {own_duration:.2f}s',font=font,fill='white')
        images.append(canvas)
    name=f'{clip.lower()}_two_angles.gif';outputs.append(name)
    images[0].save(DEST/name,save_all=True,append_images=images[1:],duration=max(20,round(duration*1000/max(1,count-1))),loop=0,disposal=2)

native=Image.new('RGB',(3*220,265),bg);draw=ImageDraw.Draw(native)
draw.text((8,8),'Proposed sprite scale: 45.25 pixels/metre',font=font,fill='white')
for i,sp in enumerate(('deer','stag','wolf')):
    row=next(q for q in frames if q['species']==sp and q['clip']=='Idle' and q['azimuth']==45 and q['phase']==0)
    native.paste(tile(row,round(512*45.25/manifest['review_pixel_per_m'])),(i*220+8,45))
    draw.text((i*220+12,238),sp.title(),font=font,fill='white')
native.save(DEST/'animals_native_scale.png');outputs.append('animals_native_scale.png')
receipt={'status':'PROPOSED, not installed','preflight':gate,'outputs':{
    name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in outputs}}
(ROOT/'art/animals/review/source_r1').mkdir(parents=True,exist_ok=True)
(ROOT/'art/animals/review/source_r1/preview.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
