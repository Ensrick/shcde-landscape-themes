"""Compose complete down/rest/rise review from actual unmodified native PNGs."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
records=[];font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
for animal in ['deer','stag']:
 base=ROOT/('work/'+animal+'_rest_r4/render_'+animal+'_rest_r4');m=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
 assert m['animal']==animal and m['camera_elevation']==30 and abs(m['scale']-.77)<1e-7
 dest=Path.home()/'Downloads/Byzantine Animal Review R2'/(animal+'_rest_r4');dest.mkdir(parents=True,exist_ok=True)
 frames=[];inputs=[];timing=[]
 for clip in ['LieDown','LyingIdle','Rise']:
  rows=[r for r in m['frames'] if r['clip']==clip];by={a:sorted([r for r in rows if r['azimuth']==a],key=lambda r:r['phase']) for a in [45,225]}
  assert all(len(v)==101 and [r['frame'] for r in v]==list(range(1,102)) for v in by.values())
  for k in range(101):
   if clip!='LieDown' and k==0:continue
   im=Image.new('RGB',(768,410),(92,99,77));d=ImageDraw.Draw(im)
   for j,a in enumerate([45,225]):
    p=ROOT/by[a][k]['image'];rgba=Image.open(p).convert('RGBA');bg=Image.new('RGBA',rgba.size,(92,99,77,255));bg.alpha_composite(rgba)
    im.paste(bg.convert('RGB').resize((384,384),Image.Resampling.LANCZOS),(j*384,0))
    d.text((j*384+8,388),f'{animal.title()} — {clip}  {a}°  f{k+1}',font=font,fill='white')
    inputs.append({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
   frames.append(im);timing.append([30,30,40][(len(frames)-1)%3])
 path=dest/'rest_cycle_two_views.gif';frames[0].save(path,save_all=True,append_images=frames[1:],duration=timing,loop=0,disposal=2)
 with Image.open(path) as gif:
  assert gif.n_frames==301
  duration=0
  for i in range(gif.n_frames):gif.seek(i);duration+=gif.info['duration']
 assert duration==sum(timing)
 records.append({'animal':animal,'output':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'frames':301,'duration_ms':duration,'source_manifest_sha256':hashlib.sha256((base/'manifest.json').read_bytes()).hexdigest(),'input_frames':inputs})
 print('CERVID_REST_CYCLE',animal,301,duration,flush=True)
out=ROOT/'work/deer_rest_r4/cycle_preview_r4.json';out.write_text(json.dumps({'status':'PROPOSED; complete reviewed source frames, no animation approval or game install','provenance':gate,'outputs':records},indent=2)+'\n',encoding='utf-8')
