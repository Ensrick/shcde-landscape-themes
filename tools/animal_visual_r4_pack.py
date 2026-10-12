"""Pack already-finished R4 native pixels; verify every atlas crop and ground pivot."""
from pathlib import Path
import json,hashlib,argparse,math
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.work=a.work.resolve();a.out=a.out.resolve();assert not a.out.exists() or not any(a.out.iterdir()),'output bank must be empty; no stale atlas reuse';a.out.mkdir(parents=True,exist_ok=True)
 plan_path=ROOT/'work/animal_export_r2/plan.json';native_path=ROOT/'work/animal_export_r2/native/native.json'
 metadata_receipt=json.loads((ROOT/'art/animals/visual_r4/native_metadata_receipt.json').read_bytes());assert sha(native_path)==metadata_receipt['sha256'],'native metadata changed'
 native_document=json.loads(native_path.read_bytes());assert native_document['source_sha256']==metadata_receipt['resources_sha256'];assert len(native_document['records'])==metadata_receipt['records']
 plan=json.loads(plan_path.read_bytes());native=native_document['records'];render={}
 receipt_path=a.work/'review.json';review=json.loads(receipt_path.read_bytes());assert review['full'],'full export required'
 assert review['finished_frames']==4504 and len(review['rows'])==4504
 inputs=json.loads((ROOT/'art/animals/visual_r4/inputs.json').read_bytes());assert sha(plan_path)==inputs['plan_sha256'];assert review['inputs_sha256']==sha(ROOT/'art/animals/visual_r4/inputs.json')
 for r in review['rows']:
  key=(r['species'],r['clip'],r['phases'],r['facing'],r['phase']);assert key not in render,key
  assert abs(r['turntable_deg']-(3-r['facing'])*45)<1e-4,'native-facing transform changed' # Blender Euler storage is float32
  render[key]=(a.work/'assets'/r['image'],r)
 for job in plan['jobs']:
  if job['species']=='boar':continue
  for facing in range(8):
   for phase in range(job['phases']):
    key=(job['species'],job['clip'],job['phases'],facing,phase);assert key in render,key
    assert render[key][1]['source_scene_sha256']==job['sha256']
 assert len(render)==sum(j['phases']*8 for j in plan['jobs'] if j['species']!='boar')
 table=['AnimalSprites/1'];keys=set();packed={};boards=[];atlas=None;slot=0;page=0;size=256;edge=2048;curx=0;cury=0;rowh=0;dedup={};gm={'body_deer':91,'body_hyena':222,'body_lion':92};pending=[];expected_pixels={}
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
    path,r=render[(b['species'],b['clip'],b['phases'],d,k)];assert sha(path)==r['finished_sha256']
    im=Image.open(path).convert('RGBA');assert im.size==(size,size)
    ax,ay=r['anchor'];assert [ax,ay]==[128,192]
    for alt in [False,True]:
     nt=native.get(b['bank']+'-'+str(n)+('x' if alt else ''))
     if nt is None:continue
     pixels=im.copy();ax,ay=r['anchor']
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
     expected_pixels[key]=(hashlib.sha256(pixels.tobytes()).hexdigest(),width,height,px,py)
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
 expected={(44,91,v['index']+1,int(v['alt']),variant) for variant in [0,1] for v in native.values() if v['bank']=='body_deer'}
 for bank,t,g in [('body_hyena',87,222),('body_lion',45,92)]:
  expected|={(t,g,v['index']+1,int(v['alt']),0) for v in native.values() if v['bank']==bank}
 assert expected==keys,('key coverage',len(keys),'missing',sorted(expected-keys)[:20],'extra',sorted(keys-expected)[:20]);assert len(keys)==7792
 # Independently decode the finished atlas and verify exact RGBA, crop dimensions and pivots for every key.
 decoded={name:Image.open(a.out/name).convert('RGBA') for name in packed};decoded_keys=set()
 for line in table[1:]:
  v=line.split('\t');key=tuple(map(int,v[:5]));assert key not in decoded_keys;decoded_keys.add(key)
  x,y,w,h=map(int,v[6:10]);assert 0<=x<x+w<=edge and 0<=y<y+h<=edge
  pixels=decoded[v[5]].crop((x,y,x+w,y+h));digest,width,height,px,py=expected_pixels[key]
  assert (hashlib.sha256(pixels.tobytes()).hexdigest(),w,h,float(v[10]),float(v[11]))==(digest,width,height,px,py),key
 assert decoded_keys==keys
 (a.out/'frames.tsv').write_text('\n'.join(table)+'\n',encoding='utf-8',newline='\n');packed['frames.tsv']=sha(a.out/'frames.tsv')
 board=Image.new('RGB',(6*280,math.ceil(len(boards)/6)*280),(92,99,77));dr=ImageDraw.Draw(board)
 for i,(s,c,im) in enumerate(boards):x=i%6*280;y=i//6*280;board.paste(im,(x+16,y),im);dr.text((x+3,y+256),s+' '+c,fill='white')
 board.save(a.work/'export_review.png')
 receipt={'state':'RENDERED proposal; author review pending; not installed','native_keys':len(keys),'atlases':page,'files_sha256':packed,'source_plan_sha256':sha(plan_path),'native_metadata_sha256':sha(native_path),'review_manifest_sha256':sha(receipt_path),'inputs_sha256':review['inputs_sha256'],'sources':{j['scene']:j['sha256'] for j in plan['jobs'] if j['species']!='boar'},'calibrations':inputs['calibrations'],'canvas':256,'packed_unique_images':len(dedup),'facings':8,'rendered_frames':len(render),'native_ppu':64,'native_cadence':'original chart-derived phases retained; actual playback still requires author QA','body_and_shadow':'pinned production troop finish_body + evaluated triangle ground-shadow alpha149; no pack-stage resizing/sharpening','alt':'native lower-body cutoff retained at fixed128,192 ground anchor','roundtrip_verified_keys':len(decoded_keys),'boar':'independently blocked; disabled'}
 (a.out/'export.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('ANIMAL_EXPORT_PACKED',len(keys),page)
if __name__=='__main__':main()
