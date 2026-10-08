"""Review complete, bounded whole-model ground contact; source local poses intact."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check
ROOT=Path(__file__).resolve().parents[1]
OUT=Path.home()/'Downloads/Byzantine Animals R1'
OUT.mkdir(parents=True,exist_ok=True)
manifest=json.loads((ROOT/'work/animals_r1/review_grounded_death_r2/manifest.json').read_text())
inputs=[Path(__file__).resolve(),ROOT/'tools/render_animal_deaths_r2.py']+[ROOT/f'assets_src/animals_quaternius/{n}.fbx' for n in ('Deer','Stag','Wolf')]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}})
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
groups={(sp,az):[r for r in manifest['frames'] if r['species']==sp and r['azimuth']==az] for sp in ('deer','stag','wolf') for az in (45,225)}
assert all(g for g in groups.values())
assert all(r['min_z']>=-.00401 and 0<=r['world_root_lift']<.25 for r in manifest['frames'])
bg=(94,103,79)
def picture(row):
    im=Image.open(ROOT/row['image']).convert('RGBA').resize((300,300),Image.Resampling.LANCZOS)
    base=Image.new('RGBA',im.size,bg+(255,));base.alpha_composite(im);return base.convert('RGB')
board=Image.new('RGB',(900,940),bg);draw=ImageDraw.Draw(board)
draw.text((8,8),'Grounded death R2 — intact source poses, whole-model Z correction',font=font,fill='white')
for r,sp in enumerate(('deer','stag','wolf')):
    g=groups[sp,45]
    for c,index in enumerate((0,len(g)//2,len(g)-1)):
        board.paste(picture(g[index]),(c*300,r*300+40))
        draw.text((c*300+8,r*300+48),f'{sp}: {g[index]["source_frame"]:.1f}',font=font,fill='white')
board.save(OUT/'grounded_death_r2_contacts.png')
duration=max(g[0]['duration'] for g in groups.values());count=max(len(g) for g in groups.values());images=[]
for i in range(count):
    canvas=Image.new('RGB',(600,940),bg);d=ImageDraw.Draw(canvas);d.text((8,8),'Grounded source death R2 / 45° and225°',font=font,fill='white')
    t=duration*i/max(1,count-1)
    for r,sp in enumerate(('deer','stag','wolf')):
        for c,az in enumerate((45,225)):
            g=groups[sp,az];phase=round(min(1,t/g[0]['duration'])*(len(g)-1))
            canvas.paste(picture(g[phase]),(c*300,40+r*300));d.text((c*300+8,r*300+48),sp.title(),font=font,fill='white')
    images.append(canvas)
images[0].save(OUT/'grounded_death_r2.gif',save_all=True,append_images=images[1:],duration=round(duration*1000/max(1,count-1)),loop=0,disposal=2)
receipt={'status':'PROPOSED, not installed','preflight':gate,'input_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
         'checked_samples':len(manifest['frames']),'world_lift_max_by_species':{sp:max(r['world_root_lift'] for r in manifest['frames'] if r['species']==sp) for sp in ('deer','stag','wolf')},
         'outputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (OUT/'grounded_death_r2_contacts.png',OUT/'grounded_death_r2.gif')}}
dest=ROOT/'art/animals/review/death_ground_r2';dest.mkdir(parents=True,exist_ok=True)
(dest/'preview.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
