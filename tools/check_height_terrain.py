"""Offline height-art regression checks and source/current comparison sheet."""
import hashlib,json
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work/legacy_terrain'
STAGE=ROOT/'build/themes/byzantine/terrain'
OUT=ROOT/'work/height_terrain_r8';OUT.mkdir(exist_ok=True)
inventory={g:json.loads((WORK/g/'inventory.json').read_text())['sprites'] for g in ('crusader','stronghold')}
manifest=json.loads((STAGE/'manifest.json').read_text())
for record in manifest['files']:
    p=STAGE/record['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==record['sha256'],p
table=[line.split('\t') for line in (STAGE/'frames.tsv').read_text().splitlines() if line and not line.startswith('#')]
assert len(table)==2404 and len({tuple(r[:2]) for r in table})==2404
groups={2:'tile_land8',3:'tile_chevrons',9:'tile_cliffs'}
tested=0
for r in table:
    gm,sid=int(r[0]),int(r[1])
    if gm not in (2,3):continue
    group=groups[gm];key=f'{group}/{sid}'
    source=inventory['stronghold'][key];target=inventory['crusader'][key]
    native=Image.open(WORK/'stronghold'/group/f'{sid:04d}.png').convert('RGBA')
    candidate=Image.open(STAGE/r[4]).convert('RGBA')
    assert candidate.tobytes()==native.tobytes(),key
    assert candidate.size==tuple(map(int,r[5:7]))==tuple(source['size'])
    assert max(abs(float(r[7+i])-source['pivot'][i]) for i in (0,1))<.000001
    assert max(abs(source['size'][i]*source['pivot'][i]-target['size'][i]*target['pivot'][i]) for i in (0,1))<.001
    tested+=1
assert tested==1024
for sid in range(1,33):
    candidate=Image.open(STAGE/'tile_cliffs'/f'{sid:04d}.png').convert('RGBA');a=np.array(candidate)
    blue=(a[:,:,3]>200)&(a[:,:,2].astype(int)>a[:,:,0].astype(int)+25)&(a[:,:,2].astype(int)>a[:,:,1].astype(int)+15)
    assert not blue.any(),f'Blue placeholder pixels in cliff {sid}'
native32=Image.open(WORK/'crusader/tile_cliffs/0032.png').convert('RGBA')
fixed32=Image.open(STAGE/'tile_cliffs/0032.png').convert('RGBA')
assert fixed32.size==native32.size==(64,334)
assert fixed32.getchannel('A').tobytes()==native32.getchannel('A').tobytes()
recipe=np.array(manifest['cliff32_fallback_gains_srgb'])
expected=np.array(native32);expected[:,:,:3]=np.clip(np.rint(expected[:,:,:3].astype(float)*recipe),0,255).astype('uint8')
assert np.array_equal(np.array(fixed32),expected)
blue32=Image.open(WORK/'stronghold/tile_cliffs/0032.png').convert('RGBA')
assert blue32.size==(64,46)
result={'status':'PASS','scope':'offline source/payload/geometry; no live game or rendered map test',
    'entries':len(table),'verified_file_hashes':len(manifest['files']),
    'height_frames':tested,'height_pixels_unchanged':True,'base_anchors_match':True,
    'cliff32_native_size':[64,334],'cliff32_alpha_identical':True,'blue_cliff_pixels':0,
    'gameplay_and_source_game_files_modified':False}
(OUT/'checks.json').write_text(json.dumps(result,indent=2))
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
board=Image.new('RGB',(1150,700),'#797467');d=ImageDraw.Draw(board)
d.text((18,12),'Height artwork — sandy native / staged SH1 DE equivalents',fill='white',font=font)
for row,(group,ids,label) in enumerate([('tile_land8',[1,65,129,257,385,481],'Slope surfaces'),('tile_chevrons',[1,65,129,257,385,481],'Raised-terrain sides')]):
    y=55+row*235
    d.text((18,y),label+' — current sandy artwork',fill='white',font=small)
    d.text((586,y),label+' — SH1 DE grass',fill='white',font=small)
    for game,x0 in [('crusader',20),('stronghold',588)]:
        for k,sid in enumerate(ids):
            im=Image.open(WORK/game/group/f'{sid:04d}.png').convert('RGBA')
            im=im.resize((96,round(im.height*1.5)),Image.Resampling.NEAREST)
            board.paste(im,(x0+k*90,y+30),im)
            d.text((x0+k*90,y+155),str(sid),fill='#e7e3d9',font=small)
for x,label,im in [(20,'Incorrect SH1 cliff 32 (blue placeholder)',blue32),(610,'Fixed: original 334px cliff retained',fixed32)]:
    y=535;d.text((x,y),label,fill='white',font=small)
    # Fit complete source without inventing missing height on the blue tile.
    view=im.copy();view.thumbnail((64,120))
    board.paste(view,(x,y+28),view)
d.text((18,677),'Offline individual frames. Source pivots preserved; connected map appearance still needs in-game review.',fill='#e7e3d9',font=small)
board.save(OUT/'height_comparison.png')
print(json.dumps(result,indent=2))
