"""Read-only Crusader animal frame-routing evidence. Native pixels stay ignored."""
from pathlib import Path
import sys,json,hashlib,re,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'ranger-sprite-prototype/.deps'))
import UnityPy
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check

p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);a=p.parse_args()
own=Path(__file__).resolve();gate=check({'input_sha256':{own.relative_to(ROOT).as_posix():hashlib.sha256(own.read_bytes()).hexdigest()}})
inventory=json.loads((ROOT/'work/native_animals_r1/inventory.json').read_text())['games']['Crusader DE']
out=ROOT/'work/animals_r1/native_audit';out.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',13)
result={'read_only':True,'art_install_ready':False,'gate':gate,'banks':{}}
sources=sorted(set(r['file'] for key in ('body_deer','body_hyena') for r in inventory['records'][key]))
for source in sources:
    path=a.game/'Stronghold Crusader Definitive Edition_Data'/source
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest==inventory['source_files'][source]['sha256'],'Native source changed since inventory'
    env=UnityPy.load(str(path));objects={o.path_id:o for o in env.objects if o.type.name=='Sprite'}
    for bank in ('body_deer','body_hyena'):
        rows=[r for r in inventory['records'][bank] if r['file']==source]
        if not rows:continue
        candidates={r['name']:r for r in rows}
        numbers=sorted({int(re.search(r'-(\d+)',r['name'])[1]) for r in rows if not r['name'].endswith('x')})
        sampled=[n for n in numbers if n%32==0]+[numbers[-1]]
        board=Image.new('RGB',(10*110,40+((len(sampled)+9)//10)*125),(87,95,77));d=ImageDraw.Draw(board)
        d.text((8,8),f'{bank} native atlas index (renderer uses index+1), every32nd image; phase labels UNVERIFIED',font=font,fill='white')
        for i,n in enumerate(sampled):
            row=candidates[f'{bank}-{n}'];im=objects[row['path_id']].read().image.convert('RGBA')
            # Never interpret transparent BC7 RGB as actual visible corruption.
            x=(i%10)*110;y=40+(i//10)*125
            board.paste(im,(x+max(0,(110-im.width)//2),y+5),im)
            d.text((x+5,y+105),str(n),font=font,fill='white')
        board.save(out/f'{bank}_native_frames.png')
        result['banks'][bank]={'source':source,'source_sha256':digest,'native_indices':numbers,
            'alt_indices':sorted({int(re.search(r'-(\d+)',r['name'])[1]) for r in rows if r['name'].endswith('x')}),
            'sample_indices':sampled,'sprite_records':len(rows),'normal_range':[numbers[0],numbers[-1]],
            'semantic_phase_mapping':'UNVERIFIED; do not modulo or substitute idle'}
(out/'inventory.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:{'records':v['sprite_records'],'normal_range':v['normal_range'],'sample_count':len(v['sample_indices'])} for k,v in result['banks'].items()},indent=2))
