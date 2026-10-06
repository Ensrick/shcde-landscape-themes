"""Compose the first bare-dirt review, preserve the installed Earth reference."""
from pathlib import Path
import argparse,json,hashlib,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/dirt_earth_r1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return [s.split('\t') for s in p.read_text().splitlines() if s and not s.startswith('#')]
ORDER=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def field(items,singles=False):
    out=Image.new('RGBA',(544,330),'#797467')
    for r,c in ORDER(8):
        sid=305+(r*8+c)%36 if singles else 393+((r//4)*2+c//4)*16+ORDER(4).index((r%4,c%4))
        im,pivot=items[sid];x=272+(c-r)*32;y=45+(r+c)*16
        out.alpha_composite(im,(round(x-im.width*pivot[0]),round(y-im.height*(1-pivot[1]))))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);p.add_argument('--snapshot',action='store_true');a=p.parse_args()
    game=a.game/'BepInEx/plugins/LandscapeThemes/themes/byzantine'
    if a.snapshot:
        reference=OUT/'reference';reference.mkdir(parents=True,exist_ok=True)
        if (reference/'manifest.json').exists():print('Existing reference preserved');return
        lookup={int(r[1]):(game/r[2],(float(r[5]),float(r[6]))) for r in rows(game/'frames.tsv') if 305<=int(r[1])<=456}
        for r in rows(game/'terrain/frames.tsv'):
            if r[0]=='55' and 305<=int(r[1])<=456 and r[2]=='0':lookup[int(r[1])]=(game/'terrain'/r[4],(float(r[7]),float(r[8])))
        rec=[]
        for sid,(source,pivot) in sorted(lookup.items()):
            dest=reference/f'{sid:04d}.png';shutil.copy2(source,dest)
            rec.append({'id':sid,'file':dest.name,'pivot':pivot,'sha256':sha(dest)})
        assert len(rec)==152
        (reference/'manifest.json').write_text(json.dumps({'state':'installed reference only','frames':rec},indent=2))
        print('Preserved152 currently installed Earth frames');return
    manifest=json.loads((OUT/'render_manifest.json').read_text())
    assert all(sha(ROOT/p)==h for p,h in manifest['inputs'].items())
    native_mask=np.zeros((32,64),bool)
    for y in range(32):
        width=4*(y+1) if y<16 else 4*(32-y);native_mask[y,32-width//2:32+width//2]=True
    look_items={};checks=[]
    for look in manifest['looks']:
        items={}
        master=Image.open(OUT/f'raw/{look}/continuous_master.png').convert('RGBA').resize((512,256),Image.Resampling.LANCZOS)
        for sid in range(305,457):
            off=sid-305
            if off>=88:
                patch=(off-88)//16;r,c=ORDER(4)[(off-88)%16];r+=(patch//2)*4;c+=(patch%2)*4
            elif off>=52:
                patch=(off-52)//9;r,c=ORDER(3)[(off-52)%9];r+=(patch//2)*4;c+=(patch%2)*4
            elif off>=36:
                patch=(off-36)//4;r,c=ORDER(2)[(off-36)%4];r+=(patch//2)*4;c+=(patch%2)*4
            else:r,c=divmod(off,8)
            x=224+(c-r)*32;y=(r+c)*16;im=master.crop((x,y,x+64,y+32))
            arr=np.array(im);opaque=arr[:,:,3]>240
            # Fill anti-aliased edge RGB from nearest original opaque dirt
            # sample; every pixel of the fixed flat footprint stays opaque.
            yy,xx=np.where(opaque)
            for y,x in zip(*np.where(native_mask&~opaque)):
                k=np.argmin((yy-y)**2+(xx-x)**2);arr[y,x,:3]=arr[yy[k],xx[k],:3]
            arr[:,:,3]=native_mask.astype(np.uint8)*255;arr[~native_mask,:3]=0
            dest=OUT/f'frames/{look}/{sid:04d}.png';dest.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(arr).save(dest)
            assert np.all(arr[native_mask,3]==255) and np.all(arr[~native_mask,3]==0)
            items[sid]=(Image.fromarray(arr),(.5,16.5/32))
            checks.append({'look':look,'id':sid,'width':64,'height':32,'ground_holes':0,'raised_geometry':False})
        look_items[look]=items
    ref=json.loads((OUT/'reference/manifest.json').read_text())
    installed={r['id']:(Image.open(OUT/'reference'/r['file']).convert('RGBA'),r['pivot']) for r in ref['frames']}
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGB',(1632,790),'#797467');d=ImageDraw.Draw(board)
    d.text((16,12),'Earth reset - downloaded Dirt material, no grass',font=font,fill='white')
    for k,(label,items) in enumerate((('Installed Earth - reference only',installed),('New dirt - standard lighting',look_items['source_light']),('New dirt - sun-soaked lighting',look_items['sun_soaked']))):
        d.text((k*544+14,48),label,font=small,fill='white');board.paste(field(items).convert('RGB'),(k*544,72))
        d.text((k*544+14,422),'Single-tile variants',font=small,fill='white');board.paste(field(items,True).convert('RGB'),(k*544,449))
    d.text((16,759),'PROPOSED - flat geometry throughout; no plants or mounds. Current installed art preserved; not installed.',font=small,fill='white')
    board.save(OUT/'dirt_earth_comparison.png')
    candidate=field(look_items['sun_soaked']);candidate.convert('RGB').resize((1088,660),Image.Resampling.NEAREST).save(OUT/'sun_soaked_earth.png')
    (OUT/'checks.json').write_text(json.dumps({'state':'PROPOSED','installed':False,'frames_per_look':152,'grass_objects':0,'sampling':'All native pieces cropped without resampling from one continuous8x8 master per look','checks':checks},indent=2))
    download=Path.home()/'Downloads/Byzantine Bare Dirt Earth R1';download.mkdir(exist_ok=True)
    for f in ('dirt_earth_comparison.png','sun_soaked_earth.png','checks.json'):shutil.copy2(OUT/f,download/f)
    print('PASS:304 flat bare-dirt frames, opaque ground, original reference retained; not installed')
if __name__=='__main__':main()
