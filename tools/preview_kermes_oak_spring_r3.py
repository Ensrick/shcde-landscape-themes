"""Compose root-aligned native-size R2/R3 fall review, no sprite rescaling."""
from pathlib import Path
import json,math,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/kermes_oak_r3';REVIEW=OUT/'review'
model=json.loads((OUT/'manifest.json').read_text());meta={}
for label,folder in [('R2','kermes_oak_r2'),('R3','kermes_oak_r3')]:
    m=json.loads((ROOT/'work'/folder/'review/render_metadata.json').read_text())
    if label=='R3':assert m['scene_sha256']==model['scene_sha256'] and len(m['frames'])==196
    meta[label]=m
fontfile=Path('C:/Windows/Fonts/arial.ttf')
font=ImageFont.truetype(str(fontfile),18) if fontfile.exists() else ImageFont.load_default()
small=ImageFont.truetype(str(fontfile),14) if fontfile.exists() else ImageFont.load_default()
stages=('sapling','young','medium','mature');images={}
for label,m in meta.items():
    raw=ROOT/m['raw_directory']
    for angle in (45,135,225,315):
        for step in range(49 if label=='R3' else 8):
            name=f'fall_a{angle}_{step:02d}.png';info=m['frames'][name];sheet=Image.open(raw/name).convert('RGBA')
            for i,stage in enumerate(stages):
                cell=sheet.crop((i*512,0,(i+1)*512,768));box=cell.getchannel('A').getbbox();assert box and 0<box[0]<box[2]<512 and 0<box[1]<box[3]<768
                root=info['roots_in_512px_cell'][stage]
                box=(math.floor(min(box[0],root[0]))-2,math.floor(min(box[1],root[1]))-2,math.ceil(max(box[2],root[0]))+2,math.ceil(max(box[3],root[1]))+2)
                im=cell.crop(box);pivot=(root[0]-box[0],root[1]-box[1])
                images[label,stage,angle,step]=(im,pivot)

def envelope(keys):
    boxes=[]
    for key in keys:
        im,p=images[key];boxes.append((-p[0],-p[1],im.width-p[0],im.height-p[1]))
    return [math.floor(min(b[0] for b in boxes)),math.floor(min(b[1] for b in boxes)),math.ceil(max(b[2] for b in boxes)),math.ceil(max(b[3] for b in boxes))]

def place(canvas,key,root):
    im,p=images[key];x=round(root[0]-p[0]);y=round(root[1]-p[1]);assert x>=0 and y>=0 and x+im.width<=canvas.width and y+im.height<=canvas.height,(key,'review clipping')
    canvas.alpha_composite(im,(x,y))

def gif(name,rows,steps,counts):
    cols=len(rows[0][1]);bounds={}
    for _,items in rows:
        assert len(items)==cols
        for item in items:
            n=49 if item[0]=='R3' else 8
            bounds[item]=envelope([(*item,step) for step in range(n)])
    cw=max(b[2]-b[0] for b in bounds.values())+24;top=min(b[1] for b in bounds.values());bottom=max(b[3] for b in bounds.values());rh=bottom-top+90
    frames=[]
    for index,step in enumerate(steps):
        canvas=Image.new('RGBA',(cw*cols,rh*len(rows)),(112,108,86,255));d=ImageDraw.Draw(canvas)
        for row,(title,items) in enumerate(rows):
            d.text((10,row*rh+8),title,fill='white',font=font)
            for col,item in enumerate(items):
                image_step=step if item[0]=='R3' else index
                b=bounds[item];root=(col*cw+12-b[0],row*rh+70-top);place(canvas,(*item,image_step),root)
                d.text((col*cw+10,row*rh+38),f'{item[1]} / {item[2]} degrees',fill='white',font=small)
        frames.append(canvas.convert('RGB').quantize(colors=160))
    frames[0].save(REVIEW/name,save_all=True,append_images=frames[1:],duration=counts,loop=0,optimize=True,disposal=2)
    # Contact, recoil, and protected endpoint; preserve native pixels.
    chosen=(34,40,48) if len(steps)==49 else (5,6,7)
    board=Image.new('RGB',(frames[0].width,frames[0].height*3))
    for i,step in enumerate(chosen):board.paste(frames[step].convert('RGB'),(0,i*frames[0].height))
    board.save(REVIEW/(Path(name).stem+'_contact.png'))

full=list(range(49));native=[0,12,18,24,30,34,40,48]
full_durations=[30,40]*24+[1100]
native_durations=[(b-a)*35 for a,b in zip(native,native[1:])]+[1100]
gif('felling_fluid_four_views.gif',[('R3 softened fall / 49 rendered samples',[('R3','mature',a) for a in (45,135,225,315)])],full,full_durations)
gif('felling_native_eight_views.gif',[('R3 / eight-pose budget comparison',[('R3','mature',a) for a in (45,135,225,315)])],native,native_durations)
gif('felling_before_after.gif',[('R2 previous / eight poses',[('R2','mature',a) for a in (45,225)]),('R3 softened / eight poses',[('R3','mature',a) for a in (45,225)])],native,native_durations)
gif('felling_all_growth.gif',[('R3 all growth stages / 49 rendered samples',[('R3',stage,45) for stage in stages])],full,full_durations)
receipt={'state':'PROPOSED fall-only correction','scene_sha256':model['scene_sha256'],'base_scene_sha256':model['spring_r3']['base_scene_sha256'],'render_recipe_sha256':meta['R3']['render_recipe_sha256'],'preview_recipe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'native_frame_budget':8,'sapling_native_frame_budget':6,'review_pose_count':49,'high_frame_review_is_native_export':False,'image_resampling':False,'frames_rendered':196,'durations_ms':full_durations,'native_comparison_durations_ms':native_durations,'live_game_timing_verified':False}
(REVIEW/'review.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('OAK_FLUID_REVIEW_OK',[(p.name,p.stat().st_size) for p in REVIEW.glob('*.gif')])
