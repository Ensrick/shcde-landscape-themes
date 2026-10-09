"""Compose the unaltered four-view pilot frames for actual visual inspection."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
base=ROOT/'work/animal_death_effects_r1';out=base/'pilot_sheets';assert not out.exists();out.mkdir();font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13);rows=[]
for animal in ('wolf','deer','stag','bear','boar'):
 m=json.loads((base/f'render_{animal}_pilot/manifest.json').read_text(encoding='utf-8'));assert m['pilot']
 for clip in ('Death','ArrowDeath'):
  sheet=Image.new('RGB',(1920,1656),(92,99,77));inputs={}
  for row,az in enumerate((45,135,225,315)):
   frames=[r for r in m['frames'] if r['clip']==clip and r['azimuth']==az];assert len(frames)==5
   for col,r in enumerate(frames):
    p=ROOT/r['image'];inputs[r['image']]=sha(p)
    with Image.open(p) as src:
     tile=Image.new('RGBA',(384,384),(92,99,77,255));tile.alpha_composite(src)
    sheet.paste(tile.convert('RGB'),(col*384,row*414+30));ImageDraw.Draw(sheet).text((col*384+6,row*414+7),f'{animal} {clip}; view{az}; frame{r["frame"]:g}',font=font,fill='white')
  p=out/f'{animal}_{clip.lower()}.jpg';sheet.save(p,quality=95,subsampling=0);rows.append({'image':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'inputs_sha256':inputs})
(out/'manifest.json').write_bytes((json.dumps({'status':'Unmodified rendered frame sheets for self-review; author verdict pending','sheets':rows},indent=2)+'\n').encode());print('PILOT_SHEETS',len(rows))
