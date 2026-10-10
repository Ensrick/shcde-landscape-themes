"""Package two corrected bear loops, preserving the current 72 other clips."""
from pathlib import Path
import sys,json,hashlib,subprocess,re,shutil
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'work/animal_completion_r1_tooling'))
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
base=ROOT/'work/bear_inplace_r1/candidate_v2';prep=json.loads((base/'prepare.json').read_bytes());render=json.loads((base/'render_full_v3/manifest.json').read_bytes());assert render['source_sha256']==prep['scene_sha256']
old=Path.home()/'Downloads/Byzantine Animal Review App';dest=Path.home()/'Downloads/Byzantine Animal Review App Bear Inplace R1';assert not dest.exists()
receipt=json.loads((old/'app_receipt.json').read_bytes())
for rel,h in {**receipt['sourceMediaHashes'],**receipt['appHashes']}.items():assert sha(old/rel)==h,rel
manifest=json.loads((old/'review_manifest.json').read_bytes());before=json.loads(json.dumps(manifest));shutil.copytree(old,dest)
ff=Path(imageio_ffmpeg.get_ffmpeg_exe());bg=(38,45,52);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16);changes=[]
for c in prep['clips']:
 name=c['clip'];first,last=c['range'];expected=list(range(first,last+1));group={az:sorted([v for v in render['frames'] if v['clip']==name and v['azimuth']==az],key=lambda v:v['frame']) for az in (45,225)}
 assert all([v['frame'] for v in rows]==expected for rows in group.values())
 # Final source pose is a checked closing endpoint; don't play it twice at wrap.
 playback=expected[:-1];video=f'media/bear_{name.lower()}_inplace_r1.mp4';poster=f'sheets/bear_{name.lower()}_inplace_r1_poster.jpg';sheet=f'sheets/bear_{name.lower()}_inplace_r1_phases.jpg'
 proc=subprocess.Popen([str(ff),'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1024x544','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(dest/video)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
 board=Image.new('RGB',(2560,2176),bg);phases=sorted(set(round((len(expected)-1)*u/9) for u in range(10)))
 for i,f in enumerate(expected):
  frame=Image.new('RGB',(1024,544),bg);draw=ImageDraw.Draw(frame)
  for col,az in enumerate((45,225)):
   row=group[az][i];p=ROOT/row['image'];assert sha(p)==row['sha256']
   with Image.open(p) as im:
    panel=Image.new('RGBA',im.size,(*bg,255));panel.alpha_composite(im.convert('RGBA'));panel=panel.convert('RGB')
   frame.paste(panel,(col*512,0));x,y=render['projected_world_zero_pixels'][str(az)];x+=col*512
   draw.line((x-5,y,x+5,y),fill=(199,143,66),width=1);draw.line((x,y-5,x,y+5),fill=(199,143,66),width=1)
   draw.text((col*512+8,514),f'Bear {name} · in place · {az}° · frame {f}',font=font,fill='white')
   if i in phases:
    k=phases.index(i);bx=k%5*512;by=k//5*1088+col*544;board.paste(frame.crop((col*512,0,(col+1)*512,544)),(bx,by))
  if i==0:frame.save(dest/poster,quality=95,subsampling=0)
  if f<last:proc.stdin.write(frame.tobytes())
 proc.stdin.close();error=proc.stderr.read();assert proc.wait()==0,error.decode();board.save(dest/sheet,quality=95,subsampling=0)
 dec=subprocess.run([str(ff),'-v','error','-threads','2','-i',str(dest/video),'-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True);assert dec.returncode==0;count=int(re.findall(r'^frame=(\d+)',dec.stdout,re.M)[-1]);assert count==len(playback)
 clip=next(v for v in manifest['clips'] if v['animal']=='bear' and v['clip']==name);original=clip.copy()
 clip.update({'video':video,'poster':poster,'sheet':sheet,'sha256':sha(dest/video),'bytes':(dest/video).stat().st_size,'decoded_frames':count,'native_samples':count,'audited_source_samples_including_closing_endpoint':len(expected),'duration_ms':round(count/30*1000),'source':prep['scene'],'source_scene_sha256':prep['scene_sha256'],'source_manifest':'work/bear_inplace_r1/candidate_v2/render_full_v3/manifest.json','status':'PROPOSED_INPLACE_R1','loop_closing_endpoint_rendered_but_not_duplicated_in_video':True})
 changes.append({'before':original,'after':clip.copy()})
manifest['mediaRevision']='Byzantine Animals Bear Inplace R1 + approved adult forelegs R2';manifest['previousManifestSha256']=sha(old/'review_manifest.json')
(dest/'review_manifest.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode());manifestsha=sha(dest/'review_manifest.json')
payload={'schema':'byzantine-animal-review-media/v1','mediaRevision':manifest['mediaRevision'],'sourceManifestSha256':manifestsha,'clips':manifest['clips']}
(dest/'data.js').write_bytes(('window.ANIMAL_REVIEW_DATA='+json.dumps(payload,ensure_ascii=True,separators=(',',':'))+';\n').encode())
# Only presentation/default selection changes; review identity and storage remain R2.
for name in ('index.html','app.js'):
 text=(dest/name).read_text(encoding='utf-8');text=text.replace('Wildlife review · R2 foreleg correction','Wildlife review · Bear in-place R1').replace("animal='deer'","animal='bear'");(dest/name).write_bytes(text.encode())
inputs={}
for c in manifest['clips']:
 for field in ('video','poster','sheet'):
  if c.get(field):inputs[c[field]]=sha(dest/c[field])
appfiles=tuple(receipt['appHashes'].keys());newreceipt={'schema':receipt['schema'],'clipCount':74,'videoBytes':sum(c['bytes'] for c in manifest['clips']),'sourceManifestSha256':manifestsha,'sourceMediaHashes':inputs,'appHashes':{n:sha(dest/n) for n in appfiles},'packagerSha256':sha(Path(__file__)),'mediaModified':True,'networkRequired':False,'officialApprovalsModified':False,'distribution':'Local personal review; original source licences remain in force.'}
(dest/'app_receipt.json').write_bytes((json.dumps(newreceipt,indent=2)+'\n').encode())
assert all(a==b for a,b in zip(before['clips'],manifest['clips']) if (a['animal'],a['clip']) not in (('bear','Walk'),('bear','Run')))
detail={'provenance':gate,'changes':changes,'retained_clips':72,'changed_clips':2,'previous_app_receipt_sha256':sha(old/'app_receipt.json'),'app_receipt_sha256':sha(dest/'app_receipt.json'),'encoder_sha256':sha(ff),'render_manifest_sha256':sha(base/'render_full_v3/manifest.json'),'saved_audit_sha256':sha(base/'saved_audit.json'),'staged_app':'Downloads/'+dest.name,'original_app_modified':False}
(dest/'bear_inplace_update_receipt.json').write_bytes((json.dumps(detail,indent=2)+'\n').encode());(base/'package_receipt.json').write_bytes((json.dumps(detail,indent=2)+'\n').encode())
print('BEAR_INPLACE_APP_READY',dest)
