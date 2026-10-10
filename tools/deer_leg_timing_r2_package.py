"""Encode corrected adult cervids; update entire offline app with exact retained media.

Create a new delivery first. Original app is only replaced after independent
validation; its old bytes must be preserved in a separate Downloads backup.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,re,shutil
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'work/animal_completion_r1_tooling'))
import imageio_ffmpeg
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
old=Path.home()/'Downloads/Byzantine Animal Review App';dest=Path.home()/'Downloads/Byzantine Animal Review App R2';assert not dest.exists()
receipt=json.loads((old/'app_receipt.json').read_bytes())
for path,h in {**receipt['sourceMediaHashes'],**receipt['appHashes']}.items():assert sha(old/path)==h,('old app changed',path)
manifest=json.loads((old/'review_manifest.json').read_bytes());oldmanifest=sha(old/'review_manifest.json');shutil.copytree(old,dest)
app=ROOT/'art/animals/review_app_r2';appfiles=('index.html','style.css','review-core.js','app.js','serve.py','README.md')
for name in appfiles:shutil.copyfile(app/name,dest/name)
ff=Path(imageio_ffmpeg.get_ffmpeg_exe());bg=(92,99,77);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15);render_inputs={};changes=[]
for animal in ('deer','stag'):
 base=ROOT/'work/deer_leg_timing_r2'/animal/'candidate_v3';audit=json.loads((base/'saved_audit.json').read_bytes());assert audit['pass']
 prep=json.loads((base/'all_clips.json').read_bytes());src=ROOT/prep['scene'];assert sha(src)==prep['scene_sha256']==audit['scene_sha256']
 bank=base/'render_full/manifest.json';render=json.loads(bank.read_bytes());assert not render['pilot'] and render['scene_sha256']==sha(src)
 for c in prep['clips']:
  if c['rest_preserved']:continue
  name=c['clip'];group={az:sorted([r for r in render['frames'] if r['clip']==name and r['azimuth']==az],key=lambda r:r['frame']) for az in (45,225)}
  first,last=map(round,c['range']);expected=list(range(first,last+1));assert all([r['frame'] for r in rows]==expected for rows in group.values())
  video=f'media/{animal}_{name.lower()}.mp4';poster=f'sheets/{animal}_{name.lower()}_poster.jpg';sheet=f'sheets/{animal}_{name.lower()}_phases.jpg'
  path=dest/video;path.unlink();proc=subprocess.Popen([str(ff),'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','800x424','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
  board=Image.new('RGB',(400*5,424*4),bg);bd=ImageDraw.Draw(board);phases=sorted(set(round((len(expected)-1)*u/9) for u in range(10)));lastim=None
  for i,f in enumerate(expected):
   frame=Image.new('RGB',(800,424),bg);d=ImageDraw.Draw(frame)
   for column,az in enumerate((45,225)):
    row=group[az][i];p=ROOT/row['image'];assert sha(p)==row['sha256'];render_inputs[row['image']]=row['sha256']
    with Image.open(p) as im:
     panel=Image.new('RGBA',im.size,(*bg,255));panel.alpha_composite(im.convert('RGBA'));panel=panel.convert('RGB').crop((56,72,456,472))
    frame.paste(panel,(column*400,0));d.text((column*400+8,402),f'{animal.title()} · {name} · {az}° · frame {f}',font=font,fill='white')
    if i in phases:
     k=phases.index(i);x=k%5*400;y=k//5*848+column*424;board.paste(panel,(x,y));bd.text((x+8,y+402),f'{az}° · frame {f}',font=font,fill='white')
   proc.stdin.write(frame.tobytes());lastim=frame
   if i==0:frame.save(dest/poster,quality=95,subsampling=0)
  hold=30 if c['blood'] else 0
  for _ in range(hold):proc.stdin.write(lastim.tobytes())
  proc.stdin.close();error=proc.stderr.read();assert proc.wait()==0,error.decode();board.save(dest/sheet,quality=95,subsampling=0)
  dec=subprocess.run([str(ff),'-v','error','-threads','2','-i',str(path),'-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True);assert dec.returncode==0;count=int(re.findall(r'^frame=(\d+)',dec.stdout,re.M)[-1]);assert count==len(expected)+hold
  original=next(v for v in manifest['clips'] if v['animal']==animal and v['clip']==name);previous=original.copy()
  original.update({'video':video,'sha256':sha(path),'bytes':path.stat().st_size,'decoded_frames':count,'native_samples':len(expected),'preview_only_corpse_hold_frames':hold,'duration_ms':round(count/30*1000),'source':prep['scene'],'source_scene_sha256':sha(src),'source_manifest':bank.relative_to(ROOT).as_posix(),'status':'PROPOSED_FORELEG_R2','poster':poster,'sheet':sheet})
  original.pop('source_review',None);original.pop('source_review_sha256',None)
  changes.append({'animal':animal,'clip':name,'before':previous,'after':original.copy(),'render_manifest_sha256':sha(bank),'audit_sha256':sha(base/'saved_audit.json')});print('CERVID_APP_VIDEO',animal,name,count,flush=True)
manifest['mediaRevision']='Byzantine Animals Foreleg Review R2';manifest['previousManifestSha256']=oldmanifest
(dest/'review_manifest.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode());manifestsha=sha(dest/'review_manifest.json')
payload={'schema':'byzantine-animal-review-media/v1','mediaRevision':manifest['mediaRevision'],'sourceManifestSha256':manifestsha,'clips':manifest['clips']}
(dest/'data.js').write_bytes(('window.ANIMAL_REVIEW_DATA='+json.dumps(payload,ensure_ascii=True,separators=(',',':'))+';\n').encode())
inputs={}
for c in manifest['clips']:
 for field in ('video','poster','sheet'):
  if c.get(field):inputs[c[field]]=sha(dest/c[field])
newreceipt={'schema':'byzantine-animal-review-package/v1','clipCount':len(manifest['clips']),'videoBytes':sum(c['bytes'] for c in manifest['clips']),'sourceManifestSha256':manifestsha,'sourceMediaHashes':inputs,'appHashes':{n:sha(dest/n) for n in (*appfiles,'data.js')},'packagerSha256':sha(Path(__file__)),'mediaModified':True,'networkRequired':False,'officialApprovalsModified':False,'distribution':'Local personal preview only; retain WildMesh and donor restrictions.'}
(dest/'app_receipt.json').write_bytes((json.dumps(newreceipt,indent=2)+'\n').encode())
detail={'provenance':gate,'changes':changes,'retained_clips':len(manifest['clips'])-len(changes),'changed_clips':len(changes),'original_app_receipt_sha256':sha(old/'app_receipt.json'),'app_receipt_sha256':sha(dest/'app_receipt.json'),'rendered_input_sha256':render_inputs,'encoder_binary_sha256':sha(ff),'original_app_modified':False}
(dest/'foreleg_update_receipt.json').write_bytes((json.dumps(detail,indent=2)+'\n').encode())
(ROOT/'work/deer_leg_timing_r2/package_receipt.json').write_bytes((json.dumps(detail,indent=2)+'\n').encode())
assert len(changes)==16 and len(manifest['clips'])==74
print('CERVID_APP_READY',dest,flush=True)
