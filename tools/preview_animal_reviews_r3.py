"""Package unmodified rendered frames as labelled contact sheets and timed GIFs."""
from pathlib import Path
import sys,json,hashlib,argparse,math
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('render_dir');p.add_argument('--pilot',action='store_true');args=p.parse_args()
BASE=ROOT/args.render_dir;manifest=json.loads((BASE/('pilot.json' if args.pilot else 'manifest.json')).read_text(encoding='utf-8'))
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12)
DEST=Path.home()/'Downloads'/('Byzantine Animal Review R2')/Path(manifest['scene']).stem;DEST.mkdir(parents=True,exist_ok=True)
def frame(row,size):
 im=Image.open(ROOT/row['image']).convert('RGBA');bg=Image.new('RGBA',im.size,(92,99,77,255));bg.alpha_composite(im);return bg.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
outputs=[]
for clip in dict.fromkeys(r['clip'] for r in manifest['frames']):
 rows=[r for r in manifest['frames'] if r['clip']==clip];angles=sorted(set(r['azimuth'] for r in rows));by={az:sorted([r for r in rows if r['azimuth']==az],key=lambda r:r['phase']) for az in angles};n=len(by[angles[0]])
 # Every pilot frame, or six evenly spaced full-action phases, at all reviewed angles.
 picks=list(range(n)) if args.pilot else sorted(set(round(i*(n-1)/5) for i in range(6)))
 board=Image.new('RGB',(len(picks)*220,len(angles)*244+30),(92,99,77));d=ImageDraw.Draw(board);d.text((6,5),manifest['animal']+' '+clip+' — PROPOSED; geometry/author review pending',font=font,fill='white')
 for j,az in enumerate(angles):
  for i,k in enumerate(picks):
   r=by[az][k];board.paste(frame(r,220),(i*220,30+j*244));d.text((i*220+5,30+j*244+220),f'{az}°  f{r["frame"]:g}',font=small,fill='white')
 path=DEST/(clip.lower()+'_phases.png');board.save(path);outputs.append({'name':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 if not args.pilot:
  images=[]
  for k in range(n):
   im=Image.new('RGB',(len(angles)*320,346),(92,99,77));d=ImageDraw.Draw(im)
   for j,az in enumerate(angles):im.paste(frame(by[az][k],320),(j*320,0));d.text((j*320+5,322),f'{clip} {az}° f{by[az][k]["frame"]:g}',font=small,fill='white')
   images.append(im)
  if clip=='Death':images.extend([images[-1]]*30)  # preview-only 1s corpse hold; source keys unchanged
  count=len(images);timing=[30,30,40]*(count//3+1);path=DEST/(clip.lower()+'_two_views.gif');images[0].save(path,save_all=True,append_images=images[1:],duration=timing[:count],loop=0,disposal=2);outputs.append({'name':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
  complete=Image.new('RGB',(8*130,math.ceil(n/8)*154),(92,99,77));d=ImageDraw.Draw(complete)
  for k,r in enumerate(by[angles[0]]):complete.paste(frame(r,130),((k%8)*130,(k//8)*154));d.text(((k%8)*130+3,(k//8)*154+130),f'f{r["frame"]:g}',font=small,fill='white')
  complete.save(BASE/(clip.lower()+'_complete.png'))
(BASE/('preview_pilot.json' if args.pilot else 'preview.json')).write_bytes((json.dumps({'provenance':gate,'source_manifest_sha256':hashlib.sha256((BASE/('pilot.json' if args.pilot else 'manifest.json')).read_bytes()).hexdigest(),'outputs':outputs,'status':'PROPOSED preview, not approval or installed art'},indent=2)+'\n').encode())
print('REVIEW_PACKAGE',str(DEST),len(outputs))
