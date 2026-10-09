"""Unmodified same-camera R14/R16 frame comparison; no image synthesis or editing."""
from pathlib import Path
import json, hashlib, sys
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
old=ROOT/'work/wolf_rest_r14_pilot/render_wolf_rest_r14_pilot'
new=ROOT/'work/wolf_rest_r16_pilot/render_wolf_rest_r16_pilot'
manifests=[json.loads((p/'pilot.json').read_text(encoding='utf-8')) for p in (old,new)]
assert manifests[0]['camera_elevation']==manifests[1]['camera_elevation']==30
assert manifests[0]['scale']==manifests[1]['scale']
assert abs(manifests[0]['scale']-.594)<1e-7
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
out=Path.home()/'Downloads/Byzantine Animal Review R2/wolf_rest_r16'
out.mkdir(parents=True,exist_ok=True)
board=Image.new('RGB',(1024,4*550),(92,99,77));d=ImageDraw.Draw(board);inputs=[]
for row,az in enumerate((45,135,225,315)):
    for col,(base,label) in enumerate(((old,'Before R14'),(new,'Raised neck/head R16'))):
        path=base/f'lyingidle_a{az}_000.png'
        im=Image.open(path).convert('RGBA');bg=Image.new('RGBA',im.size,(92,99,77,255));bg.alpha_composite(im)
        assert im.size==(512,512)
        board.paste(bg.convert('RGB'),(col*512,row*550+38))
        d.text((col*512+10,row*550+5),f'{label} — {az} degrees',fill='white',font=font)
        inputs.append({'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
path=out/'neck_before_after.png';board.save(path)
(new/'neck_comparison.json').write_bytes((json.dumps({'status':'PROPOSED; actual frame comparison, author review pending','provenance':gate,'inputs':inputs,'output':{'name':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}},indent=2)+'\n').encode())
print('NECK_COMPARISON',path)
