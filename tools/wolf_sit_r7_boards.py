"""Unmodified four-angle pose panel and dense actual-frame full-motion inspection."""
from pathlib import Path
import sys,json,hashlib,argparse
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args();base=ROOT/'work/wolf_sit_r7';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}});m=json.loads((base/('full' if a.full else 'pilot')/'manifest.json').read_text(encoding='utf-8'));font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15);bg=(85,93,74);outputs=[]
def frame(r,size):
 path=ROOT/r['image'];assert sha(path)==r['sha256'];im=Image.open(path).convert('RGBA')
 if size!=384:im=im.resize((size,size),Image.Resampling.LANCZOS)
 panel=Image.new('RGB',(size,size+32),bg);panel.paste(im,(0,32),im);ImageDraw.Draw(panel).text((6,6),f'{r["clip"]} f{r["frame"]:g}, view{r["azimuth"]}',font=font,fill='white');return panel
if not a.full:
 board=Image.new('RGB',(768,832),bg)
 for i,az in enumerate((45,135,225,315)):
  r=next(r for r in m['frames'] if r['clip']=='SittingIdle' and r['azimuth']==az and r['phase']==0);board.paste(frame(r,384),((i%2)*384,(i//2)*416))
 path=base/'seated_four_angles.png';board.save(path);outputs.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
else:
 out=base/'full_storyboards';out.mkdir(exist_ok=True)
 for clip in ('SitDown','SittingIdle','SitRise'):
  for az in (45,225):
   frames=[r for r in m['frames'] if r['clip']==clip and r['azimuth']==az];board=Image.new('RGB',(1280,1440),bg)
   for k in range(25):board.paste(frame(frames[round((len(frames)-1)*k/24)],256),((k%5)*256,(k//5)*288))
   path=out/f'{clip.lower()}_a{az}.jpg';board.save(path,quality=95,subsampling=0);outputs.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
(base/('full_storyboards.json' if a.full else 'pose_board.json')).write_text(json.dumps({'provenance':gate,'input_manifest_sha256':sha(base/('full' if a.full else 'pilot')/'manifest.json'),'scene_sha256':m['scene_sha256'],'outputs':outputs},indent=2)+'\n',encoding='utf-8');print('REVIEW_BOARDS',len(outputs))
