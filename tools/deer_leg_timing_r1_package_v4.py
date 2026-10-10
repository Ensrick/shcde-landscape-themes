"""Package complete synchronized before/candidate motion without painting asset pixels."""
from pathlib import Path
import sys,json,hashlib,subprocess,re
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'work/animal_completion_r1_tooling'))
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
beforepath=ROOT/'work/deer_demo_fit_r1/render_deer_fit_r1/manifest.json';afterpath=ROOT/'work/deer_leg_timing_r1/candidate_v3/render_complete/manifest.json'
before=json.loads(beforepath.read_bytes());after=json.loads(afterpath.read_bytes());assert not after['pilot'];assert before['scene_sha256']==sha(ROOT/before['scene']);assert after['scene_sha256']==sha(ROOT/after['scene'])
dest=Path.home()/'Downloads'/'Byzantine Deer Foreleg Review R3';assert not dest.exists();dest.mkdir()
ff=Path(imageio_ffmpeg.get_ffmpeg_exe());font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15);records=[];inputs={};bg=(92,99,77)
def panel(row):
 path=ROOT/row['image'];digest=sha(path)
 if 'sha256' in row:assert digest==row['sha256']
 inputs[row['image']]=digest
 with Image.open(path) as im:
  out=Image.new('RGBA',im.size,(*bg,255));out.alpha_composite(im.convert('RGBA'))
  # Fixed identical viewport, no pose-dependent resizing or asset-pixel repaint.
  return out.convert('RGB').crop((96,128,416,448))
for clip in ('Idle','Walk'):
 bs={az:sorted([r for r in before['frames'] if r['clip']==clip and r['azimuth']==az],key=lambda r:r['frame']) for az in (45,225)};cs={az:sorted([r for r in after['frames'] if r['clip']==clip and r['azimuth']==az],key=lambda r:r['frame']) for az in (45,225)}
 n=len(cs[45]);assert all([r['frame'] for r in rows]==list(range(1,n+1)) for rows in [*bs.values(),*cs.values()])
 video=dest/(clip.lower()+'.mp4');proc=subprocess.Popen([str(ff),'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','640x704','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
 phases=[1,79,80,81,82,84,85,86,88,101] if clip=='Idle' else [1,9,12,13,14,15,16,22,30,36]
 board=Image.new('RGB',(320*5,376*4),bg);bd=ImageDraw.Draw(board)
 for i in range(n):
  frame=Image.new('RGB',(640,704),bg);d=ImageDraw.Draw(frame)
  for row,az in enumerate((45,225)):
   for col,group in enumerate((bs,cs)):
    frame.paste(panel(group[az][i]),(col*320,row*352));d.text((col*320+8,row*352+322),f'{"Original" if col==0 else "Candidate"} | {az} deg | frame {i+1}',font=font,fill='white')
  proc.stdin.write(frame.tobytes())
  if i==0:frame.save(dest/(clip.lower()+'_poster.jpg'),quality=95,subsampling=0)
  if i+1 in phases:
   k=phases.index(i+1);x=(k%5)*320;y=(k//5)*752
   # Worst-bend phase strip includes both actual original/candidate 45-degree images.
   for col,group in enumerate((bs,cs)):
    board.paste(panel(group[45][i]),(x,y+col*376));bd.text((x+8,y+col*376+324),f'{"Original" if col==0 else "Candidate"}: frame {i+1}',font=font,fill='white')
 proc.stdin.close();err=proc.stderr.read();assert proc.wait()==0,err.decode();board.save(dest/(clip.lower()+'_phases.jpg'),quality=95,subsampling=0)
 decoded=subprocess.run([str(ff),'-v','error','-threads','2','-i',str(video),'-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True);assert decoded.returncode==0;actual=[int(x) for x in re.findall(r'^frame=(\d+)',decoded.stdout,re.M)][-1];assert actual==n,(clip,n,actual)
 records.append({'clip':clip,'video':video.name,'sha256':sha(video),'bytes':video.stat().st_size,'frames':n,'fps':30,'seconds':n/30,'poster':clip.lower()+'_poster.jpg','phases':clip.lower()+'_phases.jpg'});print('FORELEG_VIDEO',clip,n,flush=True)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Deer foreleg review R3</title><style>body{background:#20251e;color:#eee9da;font:16px system-ui;margin:24px}main{max-width:980px;margin:auto}button,select,input,textarea{font:inherit}button,select{padding:8px 12px;background:#ddd0b3;color:#282e21;border:0;border-radius:5px;margin:4px}video{display:block;max-width:100%;max-height:75vh;background:#5c634d;margin:12px 0}input[type=range]{width:min(640px,100%)}textarea{width:95%;height:74px;background:#333d2e;color:#fff;border:1px solid #788570;padding:8px}a{color:#d5cd99}.note{line-height:1.5;color:#c9cabb}#counter{font-variant-numeric:tabular-nums}details img{width:100%}h1{font-size:26px}</style><main><h1>Deer: foreleg landing review</h1><p class="note">Original on the left, candidate on the right. The two camera views and complete clips share one synchronized video. The candidate keeps the original body motion and timing; the foreleg bend follows a consistent plane instead of switching IK branches. This is an isolated idle/walk proposal. Other clips, stag/fawn and game integration remain open. Your existing animal review and approved rests are preserved.</p><select id="clip"></select><button id="play">Play / pause</button><select id="speed"><option value="1">1× original speed</option><option value="0.5">0.5×</option><option value="0.25">0.25×</option></select><video id="video" controls loop playsinline preload="auto"></video><div><button id="prev">← Frame</button><button id="next">Frame →</button><span id="counter"></span></div><input id="scrub" type="range" min="0" step="1"><p><a id="download">Video</a> · <a id="sheet">Bend and landing phases</a></p><h2 style="font-size:18px">Review notes</h2><select id="verdict"><option value="pending">Not reviewed</option><option value="accept">Looks better</option><option value="revise">Needs revision</option></select><textarea id="notes" placeholder="Which frame or view still looks wrong?"></textarea><button id="export">Export feedback</button><p class="note">Notes are local drafts bound to the exact video hash. Export and send them to record your review; this page cannot close project issues or approve installation.</p><details><summary>Sources and scope</summary><p class="note">WildMesh DEER demo: CC BY-NC 4.0. Quaternius Ultimate Animated Animal Pack: CC0. Local personal review only. Native game mapping and all other animation reviews remain open. No game files changed.</p><a href="review_receipt.json">Source/output hashes and verification receipt</a></details></main><script>
const clips=PAYLOAD,v=document.getElementById('video'),sel=document.getElementById('clip'),speed=document.getElementById('speed'),scrub=document.getElementById('scrub'),counter=document.getElementById('counter'),notes=document.getElementById('notes'),verdict=document.getElementById('verdict');let current,seekToken=0;
for(const c of clips)sel.add(new Option(c.clip,c.clip));const key=c=>'deer-foreleg-r3:'+c.sha256;function draft(c){try{return JSON.parse(localStorage.getItem(key(c)))||{verdict:'pending',notes:''}}catch{return {verdict:'pending',notes:''}}}function save(){if(current)try{localStorage.setItem(key(current),JSON.stringify({verdict:verdict.value,notes:notes.value}))}catch{}}
function update(){if(!current)return;const f=Math.max(0,Math.min(current.frames-1,Math.floor(v.currentTime*current.fps+0.001)));scrub.value=f;counter.textContent=`Frame ${f+1} / ${current.frames} · ${(v.currentTime).toFixed(2)} s`;}
function load(){save();current=clips.find(c=>c.clip===sel.value);v.pause();v.src=current.video;v.poster=current.poster;v.load();scrub.max=current.frames-1;scrub.value=0;document.getElementById('download').href=current.video;document.getElementById('sheet').href=current.phases;const d=draft(current);notes.value=d.notes;verdict.value=d.verdict;update();}
function seek(f){v.pause();f=Math.max(0,Math.min(current.frames-1,f));v.currentTime=(f+0.15)/current.fps;update();}sel.onchange=load;speed.onchange=()=>v.playbackRate=+speed.value;v.onloadedmetadata=()=>{v.playbackRate=+speed.value;update()};v.ontimeupdate=update;v.onseeked=update;document.getElementById('play').onclick=()=>v.paused?v.play():v.pause();document.getElementById('prev').onclick=()=>seek(+scrub.value-1);document.getElementById('next').onclick=()=>seek(+scrub.value+1);scrub.oninput=()=>seek(+scrub.value);notes.oninput=save;verdict.onchange=save;document.getElementById('export').onclick=()=>{save();const b=new Blob([JSON.stringify({schema:'deer-foreleg-feedback/v1',date:new Date().toISOString(),reviews:clips.map(c=>({clip:c.clip,videoSha256:c.sha256,...draft(c)}))},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='deer-foreleg-feedback-r3.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};load();
</script></html>'''.replace('PAYLOAD',json.dumps(records,separators=(',',':')))
(dest/'index.html').write_bytes(page.encode());receipt={'status':'PROPOSED complete idle/walk comparison; author acceptance OPEN','provenance':gate,'recipe_sha256':sha(Path(__file__)),'before_manifest_sha256':sha(beforepath),'candidate_manifest_sha256':sha(afterpath),'clips':records,'input_frame_sha256':inputs,'page_sha256':sha(dest/'index.html'),'encoder_binary_sha256':sha(ff),'viewport':[96,128,416,448],'source_and_old_review_modified':False,'game_files_modified':False}
(dest/'review_receipt.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode());(ROOT/'work/deer_leg_timing_r1/package_receipt.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode());print('FORELEG_REVIEW',str(dest),flush=True)
