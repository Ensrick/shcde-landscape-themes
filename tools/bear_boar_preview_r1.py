"""Complete two-view native rest previews; original PNGs composited without pixel painting."""
from pathlib import Path
import json,sys,hashlib,shutil
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15);reports=[]
for animal in ['bear','boar']:
 base=ROOT/'work/bear_boar_r1'/('render_'+animal+'_r4_full');mf=base/'manifest.json';m=json.loads(mf.read_text());scene=ROOT/m['scene'];assert sha(scene)==m['scene_sha256']
 assert not m['pilot'] and m['camera_elevation']==30 and m['review_fps']==30
 dest=Path.home()/'Downloads/Byzantine Animal Review R3'/(animal+'_native_rest_r1');dest.mkdir(parents=True,exist_ok=True)
 frames=[];timing=[];used=[];board=Image.new('RGB',(5*192,6*218),(92,99,77));bd=ImageDraw.Draw(board)
 def composite(p):
  rgba=Image.open(p).convert('RGBA');bg=Image.new('RGBA',rgba.size,(92,99,77,255));bg.alpha_composite(rgba);return bg.convert('RGB')
 for ci,clip in enumerate(['LieDown','LyingIdle','Rise']):
  by={a:sorted([v for v in m['frames'] if v['clip']==clip and v['azimuth']==a],key=lambda v:v['frame']) for a in [45,225]}
  assert len(by[45])==len(by[225]);rows=by[45];step=2 if animal=='boar' else 1
  assert all(abs(v['frame']-(1+k*step))<1e-6 for k,v in enumerate(rows))
  for k in range(len(rows)):
   if ci and k==0:continue
   im=Image.new('RGB',(768,410),(92,99,77));d=ImageDraw.Draw(im)
   for j,a in enumerate([45,225]):
    row=by[a][k];path=ROOT/row['image'];im.paste(composite(path),(384*j,0));d.text((384*j+8,388),f'{animal.title()} | {clip} | {a}deg | native f{row["frame"]:g}',font=font,fill='white');used.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
   frames.append(im);timing.append([30,30,40][(len(frames)-1)%3])
  for j,a in enumerate([45,225]):
   for col,u in enumerate([0,.25,.5,.75,1]):
    row=by[a][round((len(rows)-1)*u)];x=col*192;y=(ci*2+j)*218;board.paste(composite(ROOT/row['image']).resize((192,192),Image.Resampling.LANCZOS),(x,y));bd.text((x+3,y+194),f'{clip} {a} f{row["frame"]:g}',font=font,fill='white')
 path=dest/'rest_cycle_two_views.gif';frames[0].save(path,save_all=True,append_images=frames[1:],duration=timing,loop=0,disposal=2)
 with Image.open(path) as gif:
  assert gif.n_frames==len(frames);ms=0
  for i in range(gif.n_frames):gif.seek(i);ms+=gif.info['duration']
 assert ms==sum(timing)
 bpath=dest/'rest_phases_two_views.png';board.save(bpath)
 backup=dest/scene.name
 if not backup.exists():shutil.copy2(scene,backup)
 assert sha(backup)==sha(scene)
 report={'animal':animal,'status':'PROPOSED local review; NOT installed','source_fps':m['fps'],'display_fps':30,'original_keys_changed':False,'review_frames':len(frames),'duration_ms':ms,'native_scene_sha256':sha(scene),'private_backup':str(backup),'scene_manifest_sha256':sha(mf),'files':[{'path':str(v),'sha256':sha(v),'bytes':v.stat().st_size} for v in [path,bpath]],'input_frames':used,'release_allowed':animal!='boar'}
 reports.append(report);print('NATIVE_REST_REVIEW',animal,len(frames),ms,flush=True)
(ROOT/'work/bear_boar_r1/review_r1.json').write_bytes((json.dumps({'provenance':gate,'animals':reports},indent=2)+'\n').encode())
