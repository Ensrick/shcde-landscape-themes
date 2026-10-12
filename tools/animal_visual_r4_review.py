"""Finish and review native-size animal renders with the established troop helpers."""
from pathlib import Path
import argparse,ast,hashlib,json,math,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def load_helpers(path,digest):
    assert sha(path)==digest
    tree=ast.parse(path.read_text(encoding='utf-8'));names={'_blur_scalar','finish_body','shadow_coverage'}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert {n.name for n in nodes}==names
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())

def finish(raw,row,inp):
    p=raw/row['image'];assert sha(p)==row['sha256']
    im=Image.open(p).convert('RGBA');assert im.size==(256,256)
    a=im.getchannel('A');im=finish_body(im);assert im.getchannel('A').tobytes()==a.tobytes()
    path=raw/row['shadow'];assert sha(path)==row['shadow_sha256']
    with np.load(path) as data:cover=shadow_coverage(data['pts'],data['tris'],im.size,inp['config']['shadow']['supersample'])
    layer=Image.new('RGBA',im.size,(0,0,0,0));layer.putalpha(cover.point(lambda v:round(v*inp['config']['shadow']['alpha']/255)))
    out=Image.alpha_composite(layer,im);bounds=out.getchannel('A').getbbox();assert bounds and min(bounds[:2])>1 and max(bounds[2:])<255,(row['image'],bounds)
    return out,bounds

def paste_grounded(canvas,im,anchor,point,scale=1):
    box=im.getchannel('A').getbbox();assert box
    cropped=im.crop(box);cropped=cropped.resize((max(1,round(cropped.width*scale)),max(1,round(cropped.height*scale))),Image.Resampling.NEAREST)
    x=round(point[0]-(anchor[0]-box[0])*scale);y=round(point[1]-(anchor[1]-box[1])*scale);canvas.paste(cropped,(x,y),cropped)

def old_sprite(art,t,gm,image,variant):
    table={tuple(map(int,v[:5])):v for l in (art/'frames.tsv').read_text().splitlines()[1:] if (v:=l.split('\t'))}
    v=table[t,gm,image,0,variant];x,y,w,h=map(int,v[6:10]);im=Image.open(art/v[5]).convert('RGBA').crop((x,y,x+w,y+h))
    return im,[float(v[10])*w,(1-float(v[11]))*h]

def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',action='store_true');p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--inputs',type=Path,default=ROOT/'art/animals/visual_r4/inputs.json');a=p.parse_args()
    a.raw=a.raw.resolve();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True);inp=json.loads(a.inputs.read_bytes());manifest=json.loads((a.raw/'render.json').read_bytes());assert manifest['inputs_sha256']==sha(a.inputs)
    load_helpers(ROOT.parent/inp['troop_finisher'],inp['project_inputs'][inp['troop_finisher']])
    rows=[];images={}
    assets=a.out/'assets';assets.mkdir(exist_ok=True)
    identity={'raw_manifest_sha256':sha(a.raw/'render.json'),'finisher_sha256':sha(Path(__file__)),'inputs_sha256':sha(a.inputs)}
    checkpoint=a.out/'finish_progress.json';done={}
    if a.resume:
        old=json.loads(checkpoint.read_bytes());assert old['identity']==identity,'checkpoint source/config changed'
        done={v['image']:v for v in old['rows']};assert len(done)==len(old['rows'])
    def save_progress():
        temp=a.out/'finish_progress.tmp';temp.write_text(json.dumps({'identity':identity,'rows':rows},indent=1)+'\n',encoding='utf-8');temp.replace(checkpoint)
    for row in manifest['rows']:
        path=assets/row['image'];cached=row['clip']=='Walk' and (row['phase']==0 or row['facing']==1)
        if row['image'] in done:
            rec=done[row['image']];assert all(rec[k]==v for k,v in row.items());assert sha(path)==rec['finished_sha256'];assert rec['body_alpha_exact']
            rows.append(rec)
            if cached:im=Image.open(path).convert('RGBA')
        else:
            im,bounds=finish(a.raw,row,inp);im.save(path)
            rows.append({**row,'finished_sha256':sha(path),'bounds':list(bounds),'body_alpha_exact':True})
        if cached:images[row['species'],row['clip'],row['phases'],row['facing'],row['phase']]=im
        if len(rows)%100==0:save_progress();print('ANIMAL_R4_FINISH',len(rows),flush=True)
    save_progress();assert len(images)==107,'bounded walk cache contract'
    species=['deer','stag','fawn','wolf','bear']; labels=['Back-right','Right','Front-right','Front','Front-left','Left','Back-left','Back']
    sheet=Image.new('RGB',(8*156,5*185),(107,112,95));dr=ImageDraw.Draw(sheet)
    for si,s in enumerate(species):
        for facing in range(8):
            xx=facing*156;yy=si*185;dr.text((xx+5,yy+5),s+' / '+labels[facing],fill='white')
            paste_grounded(sheet,images[s,'Walk',8 if s=='fawn' else 16,facing,0],[128,192],(xx+78,yy+156),1.35)
    sheet.save(a.out/'corrected_directions.png')
    # Fixed4x nearest is explicitly enlarged, never sold as native-size proof.
    comparison=Image.new('RGB',(5*190,3*186),(107,112,95));dc=ImageDraw.Draw(comparison)
    native=ROOT/'work/animal_visual_r4/native';art=ROOT/'runtime/releases/animals_r2/animals'
    bindings={'deer':('body_deer',472,44,91,0),'stag':('body_deer',0,44,91,1),'fawn':('body_deer',944,44,91,0),'wolf':('body_hyena',0,87,222,0),'bear':('body_lion',0,45,92,0)}
    for si,s in enumerate(species):
        bank,start,t,gm,var=bindings[s];facing=1;native_image=Image.open(native/f'{bank}-{start+facing}.png').convert('RGBA');meta=json.loads((native/'metadata.json').read_bytes())[f'{bank}-{start+facing}'];native_anchor=[meta['pivot'][0]*native_image.width,(1-meta['pivot'][1])*native_image.height]
        old,old_anchor=old_sprite(art,t,gm,start+facing+1,var)
        for r,(im,anchor,scale,title) in enumerate([(native_image,native_anchor,1,'Native carrier (1x)'),(old,old_anchor,.64,'Installed0.2.1 (100PPU)'),(images[s,'Walk',8 if s=='fawn' else 16,facing,0],[128,192],1,'Proposed R4 (64PPU)')]):
            xx=si*190;yy=r*186;dc.text((xx+5,yy+5),s+' '+title,fill='white');paste_grounded(comparison,im,anchor,(xx+90,yy+140),scale)
    comparison.save(a.out/'game_scale_comparison.png')
    compare4=comparison.resize((comparison.width*2,comparison.height*2),Image.Resampling.NEAREST);compare4.save(a.out/'comparison_2x.png')
    for s in species:
        r=[row for row in rows if row['species']==s and row['clip']=='Walk' and row['facing']==1];r.sort(key=lambda row:row['phase']);assert len(r)==r[0]['phases']
        frames=[]
        for row in r:
            bg=Image.new('RGB',(220,150),(107,112,95));paste_grounded(bg,images[s,'Walk',row['phases'],1,row['phase']],[128,192],(100,117));frames.append(bg)
        frames[0].save(assets/(s+'_walk.gif'),save_all=True,append_images=frames[1:],duration=75,loop=0,disposal=2)
    html='''<!doctype html><meta charset="utf-8"><title>Animal facing and definition R4</title><style>body{background:#202520;color:#edf0e8;font:16px system-ui;margin:24px;max-width:1300px}h1{font-size:24px}figure{margin:12px 0}img{max-width:100%;image-rendering:pixelated}button,select{font:inherit;padding:8px;margin:8px;background:#394438;color:white;border:1px solid #647860}.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}.card{background:#333e31;padding:12px;text-align:center}small{color:#bec9b7}#directions{image-rendering:pixelated}</style><h1>Animal facing and definition — R4 proposal</h1><p>Corrected eight-direction order and native64PPU. Fixed30° camera, troop64-sample/.75-filter lighting setup, native-size rendering, projected mesh shadows and alpha-preserving interior sharpening. Original models and animations unchanged. Not installed.</p><p>Top: native carrier. Middle: failed0.2.1 at its actual smaller100PPU game-relative size. Bottom: proposed R4 at64PPU. Native carriers are gazelle/hyena/lion, not the same species as the custom models.</p><figure><img src="game_scale_comparison.png" id="comparison"><figcaption>1x game-relative pixel comparison. Browser zoom affects displayed size.</figcaption></figure><button onclick="document.getElementById('comparison').src='comparison_2x.png'">Enlarge2x nearest</button><button onclick="document.getElementById('comparison').src='game_scale_comparison.png'">Native1x</button><h2>Complete direction pilot</h2><img src="corrected_directions.png"><small>Direction sheet enlarged1.35x nearest for readability; use the comparison above for size.</small><h2>Corrected right-facing walk pilots</h2><div class="grid">'''
    html+=''.join(f'<div class="card">{s}<br><img src="assets/{s}_walk.gif"></div>' for s in species)
    html+='</div><p>These loops show source motion at75ms per native phase for review, not a measured live movement speed. All other action banks will use this same fixed-facing contract. Full export/runtime/in-game acceptance is still pending.</p>'
    clips={}
    for row in rows:
        key=f"{row['species']} / {row['clip']} / {row['phases']} phases"
        clips.setdefault(key,{}).setdefault(str(row['facing']),[]).append({'image':row['image'],'phase':row['phase']})
    for dirs in clips.values():
        for frames in dirs.values():frames.sort(key=lambda r:r['phase'])
    html+="<h2>Action frame review</h2><p>Every exported action and direction at the same fixed ground pivot. Playback speed here is a review control, not measured game cadence.</p><select id='clip'></select><select id='face'></select><button id='play'>Pause</button><input id='phase' type='range' min='0' value='0'><span id='count'></span><canvas id='frame' width='256' height='256' style='display:block;width:256px;height:256px;background:#6b705f'></canvas>"
    html+="<script>const bank="+json.dumps(clips)+";const clip=document.getElementById('clip'),face=document.getElementById('face'),slider=document.getElementById('phase'),cv=document.getElementById('frame'),ctx=cv.getContext('2d');let phase=0,playing=true,frames=[],serial=0;ctx.imageSmoothingEnabled=false;Object.keys(bank).forEach(k=>clip.add(new Option(k,k)));['Back-right','Right','Front-right','Front','Front-left','Left','Back-left','Back'].forEach((k,i)=>face.add(new Option(k,String(i))));function draw(){const token=++serial,img=new Image();img.onload=()=>{if(token!==serial)return;ctx.clearRect(0,0,256,256);ctx.drawImage(img,0,0);};img.src='assets/'+frames[phase].image;slider.value=phase;document.getElementById('count').textContent=(phase+1)+' / '+frames.length;}function select(){frames=bank[clip.value][face.value];phase=0;slider.max=frames.length-1;draw();}clip.onchange=select;face.onchange=select;slider.oninput=()=>{phase=Number(slider.value);draw();};document.getElementById('play').onclick=()=>{playing=!playing;document.getElementById('play').textContent=playing?'Pause':'Play';};select();setInterval(()=>{if(playing&&frames.length){phase=(phase+1)%frames.length;draw();}},100);</script>"
    (a.out/'index.html').write_text(html,encoding='utf-8');receipt={'state':'PROPOSED; not installed','raw_manifest_sha256':sha(a.raw/'render.json'),'finisher_sha256':sha(Path(__file__)),'inputs_sha256':sha(a.inputs),'full':manifest['full'],'finished_frames':len(rows),'clips':len(clips),'rows':rows,'native_ppu':64,'old_display_scale':.64,'phase_cadence_review_ms':75,'sources_unchanged':True}
    (a.out/'review.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('ANIMAL_R4_REVIEW_OK',len(rows),a.out/'index.html')

if __name__=='__main__':main()
