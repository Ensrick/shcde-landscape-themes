"""Read native animal rectangles/anchors and inspect lion/camel bands, without game execution."""
from pathlib import Path
import argparse,json,hashlib,re,sys,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'ranger-sprite-prototype/.deps'))
import UnityPy
from PIL import Image,ImageDraw
def main():
 p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 src=a.game/'Stronghold Crusader Definitive Edition_Data/resources.assets';env=UnityPy.load(str(src));records={};chosen={}
 for o in env.objects:
  if o.type.name!='Sprite':continue
  n=o.peek_name() or '';m=re.fullmatch(r'(body_deer|body_hyena|body_lion|body_camel)-(\d+)(x?)',n)
  if not m:continue
  s=o.read();r=s.m_Rect;pv=s.m_Pivot
  records[n]={'bank':m[1],'index':int(m[2]),'alt':bool(m[3]),'width':r.width,'height':r.height,'pivot':[pv.x,pv.y],'path_id':o.path_id}
  if m[1] in ['body_lion','body_camel'] and not m[3] and int(m[2])%8==0:chosen[n]=s
  if int(m[2])<8 and not m[3]:s.image.save(a.out/(n+'.png'))
 for bank in ['body_lion','body_camel']:
  names=sorted([n for n in chosen if n.startswith(bank+'-')],key=lambda n:records[n]['index'])
  for page in range(math.ceil(len(names)/64)):
   picks=names[page*64:page*64+64];im=Image.new('RGB',(960,35+115*math.ceil(len(picks)/8)),(87,95,77));d=ImageDraw.Draw(im);d.text((5,5),bank,fill='white')
   for i,n in enumerate(picks):
    pixels=chosen[n].image.convert('RGBA');x=i%8*120;y=35+i//8*115;im.paste(pixels,(x+(120-pixels.width)//2,y+5),pixels);d.text((x+3,y+94),n.split('-')[1],fill='white')
   im.save(a.out/f'{bank}_page{page}.png')
 data={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'records':records}
 (a.out/'native.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
 print('NATIVE_ANIMAL_KEYS',len(records),{b:sum(r['bank']==b for r in records.values()) for b in ['body_deer','body_hyena','body_lion','body_camel']})
if __name__=='__main__':main()
