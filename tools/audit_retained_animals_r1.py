"""Read-only native animal sprite inventory and local alpha-composited samples.

Extracted Firefly pixels stay in ignored work/. No game modifications or launch.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'ranger-sprite-prototype/.deps'))
import UnityPy
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):
            h.update(b)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--crusader-data',type=Path,required=True)
    p.add_argument('--stronghold-data',type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT/'work/native_animals_r1')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    own=Path(__file__).resolve()
    gate=check({'input_sha256':{own.relative_to(ROOT).as_posix():sha(own)}})
    board=Image.new('RGB',(1000,920),(80,85,75));draw=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    result={'read_only':True,'provenance_preflight':gate,'games':{}}
    for label,root,rows in [('Crusader DE',a.crusader_data,[(0,'body_wolf'),(2,'body_deer'),(4,'body_hyena')]),
                            ('Stronghold 1 DE',a.stronghold_data,[(1,'body_wolf'),(3,'body_deer'),(5,'body_bear')])]:
        files=sorted(root.glob('*.assets'));assert files,root
        data={'groups':{},'source_files':{},'records':{},'sprite_count':0}
        for source in files:
            env=UnityPy.load(str(source));sprites={}
            data['source_files'][source.name]={'sha256':sha(source),'bytes':source.stat().st_size}
            for o in env.objects:
                if o.type.name!='Sprite':continue
                data['sprite_count']+=1;n=o.peek_name() or ''
                match=re.fullmatch(r'(body_bear|body_deer|body_wolf|body_hyena|anim_dancing_bear)-(\d+)(x?)',n)
                if match:
                    base=match[1];data['groups'][base]=data['groups'].get(base,0)+1
                    data['records'].setdefault(base,[]).append({'name':n,'file':source.name,'path_id':o.path_id})
                    sprites[n]=o
            for row,base in rows:
                if base not in data['groups'] or f'{base}-0' not in sprites:continue
                draw.text((10,row*150+5),f'{label} — {base}',font=font,fill='white')
                for col,index in enumerate((0,32,64,96,128,160)):
                    sprite=sprites.get(f'{base}-{index}')
                    if sprite:
                        im=sprite.read().image.convert('RGBA')
                        board.paste(im,(col*160+20,row*150+30),im)
        result['games'][label]=data
    board.save(a.output/'animals_composited_comparison.png')
    (a.output/'inventory.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:{'sprite_count':v['sprite_count'],'groups':v['groups']}
                      for k,v in result['games'].items()},indent=2))


if __name__=='__main__':
    main()
