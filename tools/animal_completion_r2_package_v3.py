"""Portable complete animal review: existing exact GIFs + actual new PNG frames.

Only composition/encoding. Never paint or invent asset pixels, never install.
"""
from pathlib import Path
import sys,json,hashlib,html,subprocess,re,math,ast
from PIL import Image,ImageDraw,ImageFont,ImageSequence
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'work/animal_completion_r1_tooling'))
from check_asset_provenance import check
import imageio_ffmpeg
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
DL=Path.home()/'Downloads';DEST=DL/'Byzantine Animals Complete Review R2'
# Inventory the entire frozen plan BEFORE creating output or encoding anything.
source=Path(__file__).read_text(encoding='utf-8');plan_code=source[re.search(r'^for animal,folder,clips in \[',source,re.M).start():re.search(r'^# Consolidated still overview',source,re.M).start()];plan=[]
def probe(animal,clip,folder,file,source,status='PROPOSED'):plan.append(DL/folder/file)
exec(compile(ast.parse(plan_code),str(Path(__file__)), 'exec'),{'existing':probe})
assert plan and all(p.is_file() for p in plan),['MISSING_REVIEW_INPUT',*[str(p) for p in plan if not p.is_file()]]
for animal in ('boarattack','fawn','bear','wolffeeding'):
 path=ROOT/('work/animal_completion_r2' if animal=='fawn' else 'work/animal_completion_r1')/animal/'render_full/manifest.json';assert path.is_file(),path
assert not DEST.exists();DEST.mkdir();(DEST/'media').mkdir();(DEST/'sheets').mkdir()
ff=Path(imageio_ffmpeg.get_ffmpeg_exe());ffversion=subprocess.check_output([str(ff),'-version'],text=True,encoding='utf-8');font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
records=[];inputs={};bg=(92,99,77)
def decode(p):
 proc=subprocess.run([str(ff),'-v','error','-i',str(p),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats','-threads','2'],capture_output=True,text=True,encoding='utf-8');assert proc.returncode==0,proc.stderr;frames=[int(x) for x in re.findall(r'^frame=(\d+)',proc.stdout,re.M)];assert frames;return frames[-1]
def existing(animal,clip,folder,file,source,status='PROPOSED'):
 p=DL/folder/file;assert p.exists(),p;inputs[str(p.relative_to(DL)).replace('\\','/')]=sha(p)
 dst=DEST/'media'/f'{animal}_{clip.lower()}.mp4'
 with Image.open(p) as im:
  n=im.n_frames;duration=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im));assert n>1
 proc=subprocess.run([str(ff),'-v','error','-i',str(p),'-fps_mode','passthrough','-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-movflags','+faststart',str(dst)],capture_output=True,text=True);assert proc.returncode==0,proc.stderr;assert decode(dst)==n,(file,'frame coverage')
 # Thumbnail is an exact previously composed review frame, no asset adjustment.
 with Image.open(p) as im:im.seek(0);poster=DEST/'sheets'/f'{animal}_{clip.lower()}_poster.jpg';im.convert('RGB').save(poster,quality=92)
 records.append({'animal':animal,'clip':clip,'video':dst.relative_to(DEST).as_posix(),'sha256':sha(dst),'bytes':dst.stat().st_size,'decoded_frames':n,'duration_ms':duration,'source_review':str(p.relative_to(DL)).replace('\\','/'),'source_review_sha256':sha(p),'source':source,'status':status,'poster':poster.relative_to(DEST).as_posix()});print('ENCODED',animal,clip,n,flush=True)
def new(animal):
 path=ROOT/('work/animal_completion_r2' if animal=='fawn' else 'work/animal_completion_r1')/animal/'render_full/manifest.json';m=json.loads(path.read_text(encoding='utf-8'));assert not m['pilot'];assert sha(ROOT/m['scene'])==m['scene_sha256'];inputs[path.relative_to(ROOT).as_posix()]=sha(path)
 for clip in dict.fromkeys(v['clip'] for v in m['frames']):
  views={az:sorted([v for v in m['frames'] if v['clip']==clip and v['azimuth']==az],key=lambda v:v['phase']) for az in (45,225)};assert views[45] and len(views[45])==len(views[225]);frames=views[45];n=len(frames);hold=45 if clip in ('Death','ArrowDeath') else 0
  dst=DEST/'media'/f'{animal}_{clip.lower()}.mp4';proc=subprocess.Popen([str(ff),'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','576x316','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
  dense=Image.new('RGB',(10*144,math.ceil(n/10)*176),bg);dd=ImageDraw.Draw(dense)
  sheet=Image.new('RGB',(5*288,2*316),bg);picks=[round((n-1)*u) for u in (0,.25,.5,.75,1)];last=None
  for k in range(n):
   pair=Image.new('RGB',(576,316),bg);d=ImageDraw.Draw(pair)
   for j,az in enumerate((45,225)):
    row=views[az][k];p=ROOT/row['image'];assert sha(p)==row['sha256'];inputs[row['image']]=row['sha256']
    with Image.open(p) as im:panel=Image.new('RGBA',im.size,(*bg,255));panel.alpha_composite(im.convert('RGBA'));pair.paste(panel.convert('RGB'),(j*288,28))
    d.text((j*288+4,5),f'{animal} {clip} f{row["frame"]} / {az}deg',fill='white',font=font)
   proc.stdin.write(pair.tobytes());last=pair
   thumb=pair.resize((144,79),Image.Resampling.LANCZOS);dense.paste(thumb,((k%10)*144,(k//10)*176));dd.text(((k%10)*144+2,(k//10)*176+82),f'k{k} / f{frames[k]["frame"]}',font=font,fill='white')
   for c,chosen in enumerate(picks):
    if k==chosen:
     for j in range(2):sheet.paste(pair.crop((j*288,0,j*288+288,316)),(c*288,j*316))
  for _ in range(hold):proc.stdin.write(last.tobytes())
  proc.stdin.close();error=proc.stderr.read();code=proc.wait();assert code==0,error;assert decode(dst)==n+hold
  dense.save(DEST/'sheets'/f'{animal}_{clip.lower()}_complete.jpg',quality=94,subsampling=0)
  board=DEST/'sheets'/f'{animal}_{clip.lower()}_phases.jpg';sheet.save(board,quality=94,subsampling=0)
  poster=DEST/'sheets'/f'{animal}_{clip.lower()}_poster.jpg';last.save(poster,quality=94)
  records.append({'animal':'wolf' if animal=='wolffeeding' else animal,'clip':clip,'video':dst.relative_to(DEST).as_posix(),'sha256':sha(dst),'bytes':dst.stat().st_size,'decoded_frames':n+hold,'native_samples':n,'preview_only_corpse_hold_frames':hold,'duration_ms':round((n+hold)*1000/30),'source':m['scene'],'source_scene_sha256':m['scene_sha256'],'source_manifest':path.relative_to(ROOT).as_posix(),'status':'PROPOSED','poster':poster.relative_to(DEST).as_posix(),'sheet':board.relative_to(DEST).as_posix()});print('NEW_CLIP',animal,clip,n,flush=True)
new('boarattack');new('fawn');new('bear');new('wolffeeding')
for animal,folder,clips in [
 ('wolf','Byzantine Animal Review R2/wolf_native_r8',['Idle','Idle_2','Idle_2_Headlow','Walk','Gallop','Attack']),
 ('deer','Byzantine Animal Review R2/deer_fit_r1',['Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating']),
 ('stag','Byzantine Animal Review R2/stag_corpse_r2',['Idle','Idle_2','Idle_Headlow','Walk','Gallop','Eating']),
 ('boar','Byzantine Animal Actions R2/boar_locomotion',['StandIdle','Walk','Run']),
 ('boar','Byzantine Animal Actions R2/boar_secondary',['AlertIdle','Feeding','Sniffing'])]:
 for clip in clips:existing(animal,clip,folder,clip.lower()+'_two_views.gif',folder)
for animal,folder,status in [('wolf','Byzantine Animal Review R2/wolf_rest_r16','APPROVED_R16'),('deer','Byzantine Animal Review R2/deer_rest_r4','APPROVED_R4'),('stag','Byzantine Animal Review R2/stag_rest_r4','APPROVED_R4'),('boar','Byzantine Animal Review R3/boar_native_rest_r1','APPROVED_R1')]:
 if animal=='boar':existing(animal,'RestCycle',folder,'rest_cycle_two_views.gif',folder,status)
 else:
  for clip in ('LieDown','LyingIdle','Rise'):existing(animal,clip,folder,clip.lower()+'_two_views.gif',folder,status)
for clip in ('SitDown','SittingIdle','SitRise'):existing('wolf',clip,'Byzantine Wolf Sitting R2',clip.lower()+'_two_views.gif','R7 complete seated cycle','APPROVED_R7')
for animal in ('wolf','deer','stag','bear','boar'):
 for clip in ('Death','ArrowDeath'):existing(animal,clip,'Byzantine Animal Deaths R1',animal+'_'+clip.lower()+'.gif','Death effects R1; same whole fall and blood on both routes')
# Consolidated still overview taken from real decoded current-action previews.
overview=Image.new('RGB',(1200,3*292+55),bg);draw=ImageDraw.Draw(overview);draw.text((12,10),'Byzantine wildlife - full motion in review page / offline proposals',font=font,fill='white')
for i,animal in enumerate(('wolf','deer','stag','bear','boar','fawn')):
 rec=next(r for r in records if r['animal']==animal and r['clip'] in ('Idle','StandIdle'));p=DEST/rec['poster']
 with Image.open(p) as im:frame=im.convert('RGB');frame.thumbnail((580,260),Image.Resampling.LANCZOS);overview.paste(frame,((i%2)*600,(i//2)*292+55))
 draw.text(((i%2)*600+12,(i//2)*292+35),animal.title(),font=font,fill='white')
overview.save(DEST/'overview.jpg',quality=94,subsampling=0)
payload=json.dumps(records,ensure_ascii=False).replace('</','<\\/')
page='''<!doctype html><meta charset="utf-8"><title>Byzantine wildlife complete art review</title><style>body{margin:24px;background:#292d25;color:#f5f0df;font:17px system-ui}button,select{font:inherit;margin:6px;padding:8px;background:#d7ccb1;border:0;border-radius:5px}video{display:block;max-width:100%;max-height:70vh;background:#5c634d}img{max-width:100%}.note{max-width:1000px;line-height:1.5}#status{padding:10px;color:#e8d28c}a{color:#ddd09e}</style><h1>Byzantine wildlife: complete offline review</h1><p class="note">Five adults plus the fawn candidate. Choose species and action. Videos show the complete motion in two views, including recovery and corpse holds. Approved rest sources are preserved. New boar attack/fawn and other proposed clips need your review. No game files changed.</p><select id="species"></select><select id="action"></select><div id="status"></div><video id="player" controls loop playsinline preload="metadata"></video><p id="links"></p><details><summary>What still prevents a game-ready claim</summary><p class="note">Exact native state/frame/cadence/alternate-bank/age mapping, bear and boar carrier choices, all eight directional exports, shadows, installation and live acceptance remain OPEN. Boar assets are local personal preview only; public release is blocked. Darker brown bear is used throughout this round. No juvenile wolves/bears/boars or corpse-removal work.</p></details><details><summary>Coverage and source versions</summary><div id="coverage"></div></details><p><a href="overview.jpg">Six-animal overview</a> · <a href="review_manifest.json">Exact source/output hashes</a></p><script>const clips=PAYLOAD;const species=document.getElementById('species'),action=document.getElementById('action'),p=document.getElementById('player');for(const a of ['wolf','deer','stag','bear','boar','fawn'])species.add(new Option(a,a));function populate(){action.innerHTML='';let a=species.value;let rows=clips.filter(r=>r.animal===a||(a==='boar'&&r.animal==='boarattack'));for(let r of rows)action.add(new Option(r.clip,r.video));show()}function show(){let r=clips.find(r=>r.video===action.value);p.pause();p.src=r.video;p.poster=r.poster;document.getElementById('status').textContent=r.status+' · '+(r.duration_ms/1000).toFixed(2)+' seconds · '+r.decoded_frames+' decoded frames · '+r.source;document.getElementById('links').innerHTML='<a href="'+r.video+'">Open/download video</a>'+(r.sheet?' · <a href="'+r.sheet+'">Five-phase two-view sheet</a>':'');p.load()}species.onchange=populate;action.onchange=show;document.getElementById('coverage').innerHTML=clips.map(r=>'<p>'+r.animal+' / '+r.clip+' — '+r.status+'</p>').join('');populate();</script>'''.replace('PAYLOAD',payload)
(DEST/'index.html').write_text(page,encoding='utf-8',newline='\n')
receipt={'date':'2026-10-10','status':'PROPOSED complete offline art review; game/native production gates OPEN','provenance':gate,'recipe_sha256':sha(Path(__file__)),'encoder':{'package':'imageio-ffmpeg0.6.0','binary_sha256':sha(ff),'version':ffversion.splitlines()[0],'tool_only_not_redistributed':True},'clips':records,'inputs_sha256':inputs,'page_sha256':sha(DEST/'index.html'),'overview_sha256':sha(DEST/'overview.jpg'),'total_video_bytes':sum(r['bytes'] for r in records),'scope_limits':'No native mapping/export/install/game acceptance; boar personal preview only; source approvals unchanged'}
(DEST/'review_manifest.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n');(ROOT/'work/animal_completion_r2/package_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n');print('COMPLETE_REVIEW',len(records),receipt['total_video_bytes'],str(DEST),flush=True)
