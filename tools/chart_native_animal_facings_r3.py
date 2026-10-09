"""Read-only full phase-strip evidence for native animals. Pixels stay ignored."""
from pathlib import Path
import sys,json,hashlib,re,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'ranger-sprite-prototype/.deps'))
import UnityPy
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check
GAME=Path('C:/Program Files (x86)/Steam/steamapps/common/Stronghold Crusader Definitive Edition')
OUT=ROOT/'work/native_animal_facings_r3';OUT.mkdir(parents=True,exist_ok=True)
own=Path(__file__).resolve();gate=check({'input_sha256':{own.relative_to(ROOT).as_posix():hashlib.sha256(own.read_bytes()).hexdigest()}})
inv=json.loads((ROOT/'work/native_animals_r1/inventory.json').read_text(encoding='utf-8'))['games']['Crusader DE']
path=GAME/'Stronghold Crusader Definitive Edition_Data/resources.assets'
assert hashlib.sha256(path.read_bytes()).hexdigest()==inv['source_files']['resources.assets']['sha256']
env=UnityPy.load(str(path));objects={o.path_id:o for o in env.objects if o.type.name=='Sprite'}
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12);record={'status':'Observed artwork; simulation groups/cadence unverified','source_sha256':inv['source_files']['resources.assets']['sha256'],'preflight':gate,'banks':{}}
for bank in ('body_wolf','body_hyena','body_deer'):
    rows={int(re.search(r'-(\d+)',r['name'])[1]):r for r in inv['records'][bank] if r['file']=='resources.assets' and not r['name'].endswith('x')}
    starts={'body_wolf':[0,128,256,480,640,696,800,992,1024],'body_hyena':[0,128,256,480,552,760,896],'body_deer':[0,472,944,1264,1448,1560,1744,1840,2032]}[bank]
    selected=[start+i for start in starts for i in range(8) if start+i in rows]
    pages=[]
    for page in range(math.ceil(len(selected)/64)):
        picks=selected[page*64:(page+1)*64]
        im=Image.new('RGB',(8*120,35+math.ceil(len(picks)/8)*115),(87,95,77));d=ImageDraw.Draw(im);d.text((5,5),f'{bank}: contiguous8 atlas indices; facing audit, runtime phase still pending',font=font,fill='white')
        for i,n in enumerate(picks):
            sprite=objects[rows[n]['path_id']].read();pixels=sprite.image.convert('RGBA');x=(i%8)*120;y=35+(i//8)*115
            im.paste(pixels,(x+(120-pixels.width)//2,y+10),pixels);d.text((x+5,y+95),str(n),font=font,fill='white')
        name=f'{bank}_page{page}.png';im.save(OUT/name);pages.append(name)
    record['banks'][bank]={'normal_indices':sorted(rows),'sampled_indices':selected,'contact_pages':pages,'alt_indices':sorted(int(re.search(r'-(\d+)',r['name'])[1]) for r in inv['records'][bank] if r['name'].endswith('x'))}
    print('NATIVE_FACING_CHART',bank,len(rows),len(selected),len(pages),flush=True)
(OUT/'inventory.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
