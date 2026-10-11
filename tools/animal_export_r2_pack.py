"""Pack exact native sprite keys from 3D exports with stable ground pivots."""
from pathlib import Path
import json,hashlib,argparse,math
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.work=a.work.resolve();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
 plan=json.loads((a.work/'plan.json').read_bytes());native=json.loads((a.work/'native/native.json').read_bytes())['records'];render={};cal={}
 for s in ['deer','stag','fawn','wolf','bear']:
  m=json.loads((a.work/f'render_final_{s}/render.json').read_bytes()); assert m['source_plan_sha256']==sha(a.work/'plan.json'),s
  cal[s]=m['calibration']
  for r in m['rows']:render[(s,r['clip'],r['phases'],r['facing'],r['phase'])]=(a.work/f'render_final_{s}'/r['image'],r)
 table=['AnimalSprites/1'];keys=set();packed={};boards=[];atlas=None;slot=0;page=0;size=256;edge=2048;curx=0;cury=0;rowh=0;dedup={};gm={'body_deer':91,'body_hyena':222,'body_lion':92};pending=[]
 def flush():
  nonlocal atlas,page,slot,pending,curx,cury,rowh
  if atlas is None:return
  name=f'animals_{page:02}.png';path=a.out/name;atlas.save(path);packed[name]=sha(path)
  for row in pending:table.append('\t'.join(map(str,[*row[:5],name,*row[5:]])))
  page+=1;slot=0;atlas=None;pending=[];curx=cury=rowh=0
 for b in plan['bands']:
  if b['species']=='boar':continue # its native behavior adapter is independently blocked
  for k in range(b['phases']):
   for d in range(8):
    n=b['start']+k*8+d;normal=native.get(b['bank']+'-'+str(n))
    if normal is None:continue
    path,r=render[(b['species'],b['clip'],b['phases'],d,k)];assert sha(path)==r['sha256']
    im=Image.open(path).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
    # Final-size sharpening only. Preserve alpha and already-rendered material colors.
    alpha=im.getchannel('A');rgb=im.convert('RGB').filter(ImageFilter.UnsharpMask(radius=.55,percent=65,threshold=3));im=rgb.convert('RGBA');im.putalpha(alpha)
    # A deterministic flattened body silhouette, anchored at ground level,
    # matches vanilla's small shadow without noisy Cycles floor pixels.
    ax,ay=[v/2 for v in r['anchor']]
    squash=.22;shear=.22
    shadowalpha=alpha.transform((size,size),Image.Transform.AFFINE,(1,-shear/squash,shear*ay/squash,0,1/squash,ay*(1-1/squash)),resample=Image.Resampling.BICUBIC).point(lambda v:round(v*.27))
    shadow=Image.new('RGBA',(size,size),(20,22,18,0));shadow.putalpha(shadowalpha)
    im=Image.alpha_composite(shadow,im)
    for alt in [False,True]:
     nt=native.get(b['bank']+'-'+str(n)+('x' if alt else ''))
     if nt is None:continue
     pixels=im.copy();ax,ay=[v/2 for v in r['anchor']]
     if alt:
      # Native alternative images omit submerged lower body/shadow. Preserve
      # the world pivot; mask the same number of native pixels below the cutoff.
      removed=normal['pivot'][1]*normal['height']-nt['pivot'][1]*nt['height']
      if removed>0:ImageDraw.Draw(pixels).rectangle((0,max(0,math.floor(ay-removed)),size,size),fill=(0,0,0,0))
     box=pixels.getchannel('A').getbbox();assert box,(b,n,alt,'empty render')
     assert box[0]>0 and box[1]>0 and box[2]<size and box[3]<size,(b,n,'render crop',box)
     assert 0<=ax<=size and 0<=ay<=size,(b,n,'pivot bounds')
     left=max(0,min(box[0],math.floor(ax))-2);top=max(0,min(box[1],math.floor(ay))-2)
     right=min(size,max(box[2],math.ceil(ax)+1)+2);bottom=min(size,max(box[3],math.ceil(ay)+1)+2)
     pixels=pixels.crop((left,top,right,bottom));width,height=pixels.size
     px=round((ax-left)/width,7);py=round(1-(ay-top)/height,7)
     signature=hashlib.sha256(pixels.tobytes()).hexdigest()+f':{width}:{height}:{px}:{py}'
     key=(b['carrier'],gm[b['bank']],n+1,int(alt),b['variant']);assert key not in keys,key;keys.add(key)
     if signature in dedup:
      name,x,y,w,h,px,py=dedup[signature];table.append('\t'.join(map(str,[*key,name,x,y,w,h,px,py])))
     else:
      if curx+width>edge:curx=0;cury+=rowh;rowh=0
      if cury+height>edge:flush()
      if atlas is None:atlas=Image.new('RGBA',(edge,edge),(0,0,0,0))
      x=curx;y=cury;atlas.paste(pixels,(x,y));curx+=width;rowh=max(rowh,height)
      name=f'animals_{page:02}.png';dedup[signature]=(name,x,y,width,height,px,py)
      pending.append([*key,x,y,width,height,px,py])
     if k==0 and not alt and d==0:boards.append((b['species'],b['clip'],pixels))
     slot+=1
     
 flush()
 for variant in [0,1]:
  expected={(44,91,v['index']+1,int(v['alt']),variant) for v in native.values() if v['bank']=='body_deer'}
  assert expected<=keys,('missing deer native keys',sorted(expected-keys)[:20])
 for bank,t,g in [('body_hyena',87,222),('body_lion',45,92)]:
  expected={(t,g,v['index']+1,int(v['alt']),0) for v in native.values() if v['bank']==bank};assert expected<=keys,(bank,'missing',sorted(expected-keys)[:20])
 (a.out/'frames.tsv').write_text('\n'.join(table)+'\n',encoding='utf-8',newline='\n');packed['frames.tsv']=sha(a.out/'frames.tsv')
 board=Image.new('RGB',(6*280,math.ceil(len(boards)/6)*280),(92,99,77));dr=ImageDraw.Draw(board)
 for i,(s,c,im) in enumerate(boards):x=i%6*280;y=i//6*280;board.paste(im,(x+16,y),im);dr.text((x+3,y+256),s+' '+c,fill='white')
 board.save(a.work/'export_review.png')
 receipt={'state':'RENDERED for private author QA; boar native adapter withheld','native_keys':len(keys),'atlases':page,'files_sha256':packed,'source_plan_sha256':sha(a.work/'plan.json'),'sources':{j['scene']:j['sha256'] for j in plan['jobs']},'calibrations':cal,'canvas':256,'packed_unique_images':len(dedup),'native_pixel_scale':128,'resolution':256,'supersampling':2,'facings':8,'native_cadence':'chart-derived exact bands; live cadence validation pending','body_and_shadow':'Cycles body plus clean silhouette squash=.22 shear=.22 opacity=.27; ground anchored, native single-body draw','alt':'native lower-body cut preserved at ground anchor','boar':'art staged separately; no camel conversion or aggressive boar installed'}
 (a.out/'export.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('ANIMAL_EXPORT_PACKED',len(keys),page)
if __name__=='__main__':main()
