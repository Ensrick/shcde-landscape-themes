"""Lossless frame composition of actual Blender death/effect reviews."""
from pathlib import Path
import sys,json,hashlib,html
from PIL import Image,ImageDraw,ImageFont,ImageSequence
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
base=ROOT/'work/animal_death_effects_r1';destination=Path.home()/'Downloads/Byzantine Animal Deaths R1';assert not destination.exists();destination.mkdir()
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13);background=(92,99,77);outputs=[];inputs={}
def paint(row,caption):
 p=ROOT/row['image'];inputs[row['image']]=sha(p)
 with Image.open(p) as src:
  assert src.mode=='RGBA' and src.size==(384,384)
  alpha=src.getchannel('A');box=alpha.getbbox();assert box is not None and min(box[:2])>0 and max(box[2:])<384,(p,'alpha crop')
  im=Image.new('RGBA',(384,384),(*background,255));im.alpha_composite(src)
 panel=Image.new('RGB',(384,414),background);panel.paste(im.convert('RGB'),(0,30));ImageDraw.Draw(panel).text((7,7),caption,font=small,fill='white');return panel
page='<!doctype html><meta charset="utf-8"><title>Animal death review</title><style>body{background:#5c634d;color:white;font:18px Arial}img{max-width:100%}section{margin:3em 0}</style><h1>Animal deaths and darker brown bear</h1><p>Offline review; no game files changed. Ordinary and arrow versions use identical body motion. Boar images are local personal previews only.</p>'
for animal in ('wolf','deer','stag','bear','boar'):
 p=base/('render_'+animal+'_full/manifest.json');m=json.loads(p.read_text(encoding='utf-8'));assert not m['pilot'];assert sha(ROOT/m['scene'])==m['scene_sha256'];inputs[p.relative_to(ROOT).as_posix()]=sha(p)
 for clip in ('Death','ArrowDeath'):
  views=[[r for r in m['frames'] if r['clip']==clip and r['azimuth']==az] for az in (45,225)];assert views[0] and len(views[0])==len(views[1]);frames=[];durations=[]
  for k,(a,b) in enumerate(zip(*views)):
   pair=Image.new('RGB',(768,444),background);ImageDraw.Draw(pair).text((8,6),f'{animal.title()} {clip}: frame {a["frame"]:g} | {k+1}/{len(views[0])}',font=font,fill='white')
   for i,row in enumerate((a,b)):pair.paste(paint(row,f'view {row["azimuth"]}; original {m["source_fps"]:g} fps'),(i*384,30))
   frames.append(pair);durations.append(round((k+1)*100/30)*10-round(k*100/30)*10)
  for k in range(30):
   hold=frames[len(views[0])-1].copy();ImageDraw.Draw(hold).rectangle((0,0,768,30),fill=background);ImageDraw.Draw(hold).text((8,6),f'{animal.title()} {clip}: grounded final corpse hold {k+1}/30',font=font,fill='white');frames.append(hold);durations.append(round((len(durations)+1)*100/30)*10-round(len(durations)*100/30)*10)
  gif=destination/f'{animal}_{clip.lower()}.gif';frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=False)
  with Image.open(gif) as dec:
   count=dec.n_frames;duration=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(dec));assert count==len(frames) and duration==sum(durations)
  board=Image.new('RGB',(1920,828),background)
  for c,u in enumerate((0,.25,.5,.75,1)):
   k=round((len(views[0])-1)*u)
   for v in range(2):board.paste(paint(views[v][k],f'{animal} {clip} frame {views[v][k]["frame"]:g}, view {views[v][k]["azimuth"]}'),(c*384,v*414))
  bp=destination/f'{animal}_{clip.lower()}_phases.jpg';board.save(bp,quality=95,subsampling=0)
  outputs.append({'animal':animal,'clip':clip,'source_frames_per_view':len(views[0]),'decoded_gif_frames':count,'duration_ms':duration,'gif':gif.name,'gif_sha256':sha(gif),'board':bp.name,'board_sha256':sha(bp)})
  page+=f'<section><h2>{html.escape(animal.title())}: {clip}</h2><img src="{gif.name}"><p><a href="{bp.name}">Five-phase sheet</a></p></section>'
 if animal=='bear':
  board=Image.new('RGB',(768,858),background)
  for v,az in enumerate((45,225)):
   for c,state in enumerate(('Current','DarkerBrown')):
    row=next(r for r in m['comparisons'] if r['azimuth']==az and r['state']==state);board.paste(paint(row,f'{state}; view {az}; same light and model'),(c*384,v*429))
  bp=destination/'bear_darker_comparison.png';board.save(bp);outputs.append({'animal':'bear','comparison':bp.name,'sha256':sha(bp)});page='<p>Matched bear comparison</p><img src="bear_darker_comparison.png">'+page
(destination/'index.html').write_bytes(page.encode('utf-8'))
receipt={'status':'PROPOSED offline review; no export/install','provenance':gate,'outputs':outputs,'inputs_sha256':inputs,'review_page_sha256':sha(destination/'index.html'),'recipe_sha256':sha(Path(__file__))}
(destination/'review_manifest.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
(base/'package_receipt.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode());print('PACKAGED',len(outputs),str(destination))
