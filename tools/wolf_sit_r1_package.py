"""Assemble actual calibrated wolf frames; no painted or generated replacement frames."""
from pathlib import Path
import sys,json,hashlib,argparse,html
from PIL import Image,ImageDraw,ImageFont,ImageSequence
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--scene',default='work/wolf_sit_r1');p.add_argument('--out');a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}});base=ROOT/a.scene;bank=base/('pilot' if a.pilot else 'full');m=json.loads((bank/'manifest.json').read_text(encoding='utf-8'));dest=Path(a.out) if a.out else base/('pilot_review' if a.pilot else 'full_review');dest.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13);bg=(85,93,74);outputs=[]
def panel(r):
 path=ROOT/r['image'];assert sha(path)==r['sha256'];im=Image.open(path).convert('RGBA');frame=Image.new('RGB',(384,416),bg);frame.paste(im,(0,32),im);ImageDraw.Draw(frame).text((7,7),f'{r["clip"]}: f{r["frame"]:g}, view {r["azimuth"]}',font=small,fill='white');return frame
page='<!doctype html><meta charset="utf-8"><title>Wolf sitting review</title><style>body{background:#555d4a;color:white;font:18px Arial}img{max-width:100%}section{margin:3em 0}</style><h1>Wolf sit-down, seated rest and get-up</h1><p>Separate offline candidate. Approved side-lying rest is preserved. Source movement is adapted from complete credited bear clips; canine fit requires review. No game files changed.</p>'
sequence=[];captions=[]
for clip in ('SitDown','SittingIdle','SitRise'):
 views={az:[r for r in m['frames'] if r['clip']==clip and r['azimuth']==az] for az in ((45,135,225,315) if a.pilot else (45,225))};assert all(views.values());count=len(views[45]);assert all(len(v)==count for v in views.values())
 board=Image.new('RGB',(1920,416*len(views)),bg)
 for j,(az,frames) in enumerate(views.items()):
  for c,u in enumerate((0,.25,.5,.75,1)):board.paste(panel(frames[round((count-1)*u)]),(c*384,j*416))
 bp=dest/f'{clip.lower()}_phases.jpg';board.save(bp,quality=95,subsampling=0);outputs.append({'file':bp.name,'sha256':sha(bp)});page+=f'<section><h2>{clip}</h2><a href="{bp.name}">Phase sheet</a>'
 if not a.pilot:
  pairs=[]
  for k in range(count):
   pair=Image.new('RGB',(768,416),bg)
   for j,az in enumerate((45,225)):pair.paste(panel(views[az][k]),(j*384,0))
   pairs.append(pair)
  sequence.extend(pairs);captions.extend([clip]*count)
  durations=[round((k+1)*100/30)*10-round(k*100/30)*10 for k in range(count)];gp=dest/f'{clip.lower()}_two_views.gif';pairs[0].save(gp,save_all=True,append_images=pairs[1:],duration=durations,loop=0,disposal=2,optimize=False)
  with Image.open(gp) as im:decoded=im.n_frames;total=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))
  assert decoded==count and total==sum(durations);outputs.append({'file':gp.name,'sha256':sha(gp),'frames':decoded,'duration_ms':total});page+=f'<p><img src="{gp.name}"></p>'
 page+='</section>'
if sequence:
 durations=[round((k+1)*100/30)*10-round(k*100/30)*10 for k in range(len(sequence))];gp=dest/'complete_sitting_sequence.gif';sequence[0].save(gp,save_all=True,append_images=sequence[1:],duration=durations,loop=0,disposal=2,optimize=False)
 with Image.open(gp) as im:count=im.n_frames;total=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))
 assert count==len(sequence) and total==sum(durations);outputs.append({'file':gp.name,'sha256':sha(gp),'frames':count,'duration_ms':total});page=page.replace('<section>','<h2>Complete sequence, two views</h2><img src="complete_sitting_sequence.gif"><section>',1)
(dest/'index.html').write_text(page,encoding='utf-8');outputs.append({'file':'index.html','sha256':sha(dest/'index.html')});receipt={'status':m['status'],'scene_sha256':m['scene_sha256'],'input_manifest_sha256':sha(bank/'manifest.json'),'provenance':gate,'outputs':outputs};(dest/'review_manifest.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');(base/('pilot_package.json' if a.pilot else 'full_package.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('PACKAGED',str(dest),len(outputs))
