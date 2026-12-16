"""Tile approved house art into private per-map GM7 frames; never edit source art."""
from pathlib import Path
import json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT.parent/'byzantine-building-preview'
OUT=ROOT/'build/themes/byzantine/buildings'
REVIEW=ROOT/'work/hovels_install'
STARTS=[765,781,797,813,1192,1208,1224]
SIZE=(320,448)
AX,AY=160,416.5
POSITIONS=[(AX+(col-(count-1)/2)*64,AY-row*16)
           for row,count in enumerate([1,2,3,4,3,2,1]) for col in range(count)]
META={r['index']:r for r in json.loads((ART/'hovels_r1/native_survey/metadata.json').read_text()) if r['group']=='tile_buildings2'}
OUT.mkdir(parents=True,exist_ok=True);REVIEW.mkdir(parents=True,exist_ok=True)
table=['# private per-map Byzantine houses; GM7; ppu64; native base anchor16.5',
       '# targetGM\ttargetID\tsourceGM\tsourceID\tfile\tw\th\tpivotX\tpivotY\tppu']
records=[];files=[];checks=[]
board=Image.new('RGB',(1280,1040),'#797467')
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
for variant,start in enumerate(STARTS,1):
    path=ART/('hovels_r4' if variant<=3 else 'hovels_r3')/'generated'/f'byzantine_hovel_{variant:02d}.png'
    raw=Image.open(path).convert('RGBA')
    assert raw.getchannel('A').getextrema()==(0,255)
    box=raw.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox()
    box=(max(0,box[0]-2),max(0,box[1]-2),min(raw.width,box[2]+2),min(raw.height,box[3]+2))
    crop=raw.crop(box);factor=256/crop.width
    resized=crop.resize((256,round(crop.height*factor)),Image.Resampling.LANCZOS)
    target=Image.new('RGBA',SIZE)
    target.alpha_composite(resized,((SIZE[0]-resized.width)//2,433-resized.height))
    pixels=np.array(target)
    owner=np.full((SIZE[1],SIZE[0]),-1,dtype=np.int16)
    # Use the original building's front/back surface ownership where it exists.
    # New roof/outline pixels fall back to the nearest front column within the
    # same 4x4 footprint. Each pixel has one owner, so alpha cannot double up.
    for j in reversed(range(16)):
        stock=META[start+j]
        assert stock['size'][0]==64 and stock['ppu']==64
        native=Image.open(ART/f'hovels_r1/native_survey/tile_buildings2/{start+j:04d}.png').convert('RGBA')
        a=np.asarray(native.getchannel('A'));sx,sy=POSITIONS[j]
        x=round(sx-native.width*stock['pivot'][0])
        y=round(sy-native.height*(1-stock['pivot'][1]))
        y0=max(0,y);y1=min(SIZE[1],y+native.height)
        x0=max(0,x);x1=min(SIZE[0],x+native.width)
        owner[y0:y1,x0:x1][a[y0-y:y1-y,x0-x:x1-x]>8]=j
    for x in range(SIZE[0]):
        eligible=[j for j,(sx,sy) in enumerate(POSITIONS) if sx-32<=x<sx+32]
        if eligible:owner[:,x][owner[:,x]<0]=min(eligible)
    assert np.all(owner[pixels[:,:,3]>0]>=0),'Source pixels outside footprint'
    rebuilt=Image.new('RGBA',SIZE)
    nonempty=0
    for j,(sx,sy) in enumerate(POSITIONS):
        sid=start+j;x=int(sx-32);bottom=int(sy+16.5)
        active=(owner==j)&(pixels[:,:,3]>0)
        yy,xx=np.where(active)
        top=int(yy.min()) if len(yy) else bottom-32
        # Domestic props/grass can overhang a tile's usual bottom crop. Expand
        # that rect and compensate the pivot; do not move the image or clip it.
        if len(yy):bottom=max(bottom,int(yy.max())+1)
        h=bottom-top
        assert h>=1 and (not len(yy) or yy.max()<bottom),'Art extends below owning tile'
        part=pixels[top:bottom,x:x+64].copy()
        part[:,:,3][owner[top:bottom,x:x+64]!=j]=0
        im=Image.fromarray(part);rel=f'tile_buildings2/{sid:04d}.png'
        dest=OUT/rel;dest.parent.mkdir(exist_ok=True);im.save(dest)
        table.append(f'7\t{sid}\t0\t0\t{rel}\t64\t{h}\t0.5\t{(bottom-sy)/h}\t64')
        files.append({'path':rel,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
        rebuilt.alpha_composite(im,(x,top))
        nonempty+=bool(len(yy))
    # Transparent RGB is immaterial; visible RGBA and the entire alpha must match.
    a=np.array(rebuilt);visible=pixels[:,:,3]>0
    assert np.array_equal(a[:,:,3],pixels[:,:,3])
    assert np.array_equal(a[visible],pixels[visible]),'Tile assembly changed visible artwork'
    target.save(REVIEW/f'house_{variant:02d}_source.png')
    rebuilt.save(REVIEW/f'house_{variant:02d}_assembled.png')
    dx=((variant-1)%4)*320;dy=((variant-1)//4)*510
    board.paste(rebuilt,(dx,dy+26),rebuilt)
    ImageDraw.Draw(board).text((dx+10,dy+6),f'{variant:02d}: {start}–{start+15}',fill='white',font=font)
    records.append({'variant':variant,'first':start,'count':16,'source':str(path),
                    'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                    'source_crop':box,'uniform_scale':factor,'footprint':[4,4]})
    checks.append({'variant':variant,'frames':16,'nonempty_frames':nonempty,'visible_rgba_exact_reassembly':True,'world_anchor_position_preserved':True})
tsv=OUT/'frames.tsv';tsv.write_text('\n'.join(table)+'\n',encoding='utf-8')
files.insert(0,{'path':'frames.tsv','sha256':hashlib.sha256(tsv.read_bytes()).hexdigest()})
manifest={'schema':'landscape_byzantine_hovels/1','entries':112,'variants':records,'files':files,
          'scope':'Complete Arabian adobe hovel variants only, per-map theme; no global override',
          'art':'R4 roofs 1–3 approved; R3 houses4–7; uniform 256px footprint width, original aspect ratios',
          'construction_and_ruins':'Native construction overlays, burning and ruins remain native; gameplay untouched',
          'ownership':'Original native surface mask, front-column fallback for new geometry; visual unit overlap needs QA'}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(REVIEW/'checks.json').write_text(json.dumps({'pass':True,'entries':112,'checks':checks},indent=2),encoding='utf-8')
board.save(REVIEW/'assembled_hovels.png')
print(json.dumps({'entries':112,'variants':7,'all_visible_pixels_reassemble_exactly':True,'out':str(OUT)}))
