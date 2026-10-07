"""Package the complete reviewed-frame candidate and compose author review media.

Provisional candidate only, not an author-approved FINAL export or installation.
Every atlas crop is checked against its source pixels and rooted pivot.
"""
from pathlib import Path
import json,hashlib,math,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/kermes_oak_r1'
model=json.loads((OUT/'manifest.json').read_text());meta=json.loads((OUT/'review/render_metadata.json').read_text())
assert meta['scene_sha256']==model['scene_sha256'] and not meta['pilot']
RAW=ROOT/meta['raw_directory'];REVIEW=OUT/'review';PACKAGE=OUT/'package';PACKAGE.mkdir(exist_ok=True)
stages=('sapling','young','medium','mature');angles=(45,135,225,315)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
images={};checks=[];rows=['# LandscapeThemes trees/1; proposed kermes oak; native images 1-based, frame IDs 0-based',
    '# variant\tgm\tframe\tatlas\tx\ty\tw\th\tpivotX\tpivotY\tppu\tmaterial\tview']
for az in angles:
    items=[]
    for spec in model['frames']:
        candidates=[(name,m) for name,m in meta['frames'].items() if m['azimuth']==az and m['modes'][spec['stage']]==spec['mode'] and (m['poses'][spec['stage']]==spec['pose'] or spec['mode']=='stump')]
        assert candidates,(az,spec)
        name,m=candidates[0];column=stages.index(spec['stage']);frame=Image.open(RAW/name).convert('RGBA').crop((column*512,0,(column+1)*512,768))
        box=frame.getchannel('A').getbbox();assert box and box[0]>0 and box[2]<512 and box[1]>0 and box[3]<768,(az,spec,box,'clipping')
        rx,ry=m['roots_in_512px_cell'][spec['stage']]
        left=math.floor(min(box[0],rx))-3;top=math.floor(min(box[1],ry))-3;right=math.ceil(max(box[2],rx))+3;bottom=math.ceil(max(box[3],ry))+3
        assert left>=0 and top>=0 and right<=512 and bottom<=768,(az,spec,'root-crop outside view')
        crop=frame.crop((left,top,right,bottom));pivot=((rx-left)/crop.width,1-(ry-top)/crop.height)
        assert all(0<=v<=1 for v in pivot);rgba=np.array(crop);assert np.isfinite(rgba).all()
        items.append({'spec':spec,'image':crop,'pivot':pivot,'source':name});images[az,spec['id']]=(crop,pivot)
    width=2048;x=3;y=3;rowheight=0
    for item in sorted(items,key=lambda i:-i['image'].height):
        w,h=item['image'].size
        if x+w+3>width:x=3;y+=rowheight+3;rowheight=0
        item['xy']=(x,y);x+=w+3;rowheight=max(rowheight,h)
    height=math.ceil((y+rowheight+3)/4)*4;atlas=Image.new('RGBA',(width,height));records=[]
    directory=PACKAGE/'kermes01'/f'view{az}';directory.mkdir(parents=True,exist_ok=True)
    for item in sorted(items,key=lambda i:i['spec']['id']):
        x,y=item['xy'];im=item['image'];atlas.paste(im,(x,y));px,py=item['pivot'];sid=item['spec']['id']
        rows.append('\t'.join(map(str,('kermes01',70,sid,f'kermes01/view{az}/atlas.png',x,height-y-im.height,im.width,im.height,px,py,64,'Plain',az))))
        assert atlas.crop((x,y,x+im.width,y+im.height)).tobytes()==im.tobytes()
        records.append(dict(item['spec'],rect=[x,height-y-im.height,im.width,im.height],pivot=[px,py],rgba_sha256=hashlib.sha256(im.tobytes()).hexdigest()))
    atlas.save(directory/'atlas.png');(directory/'atlas.json').write_text(json.dumps({'frames':records,'ppu':64,'material':'Plain','view':az},indent=2)+'\n')
    checks.append({'view':az,'frames':len(records),'atlas_size':[width,height],'sha256':hashlib.sha256((directory/'atlas.png').read_bytes()).hexdigest(),'unscaled_exact_pixels':True,'root_pivots_in_bounds':True})
(PACKAGE/'trees.tsv').write_text('\n'.join(rows)+'\n')
credits='''Animated Oak Trees — Jagobo
https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e
Creative Commons Attribution 4.0 International
https://creativecommons.org/licenses/by/4.0/
Changes: selected upright oak, compact crown and evergreen-inspired leaf material,
four growth sizes, sampled source WindSwayAnimation excursion, rooted cuts,
ground-contact felling and progressive harvesting, isometric Cycles renders.
Generic donor leaf silhouette retained: stylized Kermes-oak candidate.
No Firefly pixels or third-party source-model archive in this package.
'''
(PACKAGE/'CREDITS.txt').write_text(credits,encoding='utf-8')
(PACKAGE/'manifest.json').write_text(json.dumps({'schema':'landscape_theme_trees/1','status':'PROPOSED complete atlas candidate; author review pending, not installed','source_scene_sha256':model['scene_sha256'],'native_frames':592,'variants':[{'name':'kermes01','gm':70,'frames':592}],'checks':checks,'input_sha256':model['input_sha256']},indent=2)+'\n')
def paste_root(canvas,im,pivot,root):
    x=round(root[0]-im.width*pivot[0]);y=round(root[1]-im.height*(1-pivot[1]));canvas.alpha_composite(im,(x,y))
def board(ids,title,filename):
    cellw,cellh=420,340;canvas=Image.new('RGBA',(cellw*len(ids),60+cellh*4),(112,108,86,255));d=ImageDraw.Draw(canvas);d.text((12,10),title,fill='white',font=font)
    for r,az in enumerate(angles):
        for c,sid in enumerate(ids):
            im,pivot=images[az,sid];root=(cellw*c+cellw*.48,60+cellh*r+cellh-38);paste_root(canvas,im,pivot,root)
            d.text((cellw*c+10,60+cellh*r+8),f'{az} deg / frame {sid}',fill='white',font=small)
    canvas.convert('RGB').save(REVIEW/filename)
board([75,50,25,0],'Kermes oak candidate: 4 growth stages / 4 facings, native pixels','growth_four_views.png')
board([100,104,107,112,114,115,116],'Mature: fall, diminishing crown, logs, stump — native pixels','harvesting_four_views.png')
# GIFs use the pinned native animation orders, not arbitrary looping frame IDs.
tables=json.loads((ROOT/'art/kermes_oak/native_tables.json').read_text())['tables']
for kind,order,duration in [('wind',[i-1 for i in tables['standing_normal']['values_before_terminator']],70),('gust',[i-1 for i in tables['standing_gust']['values_before_terminator']],45),('felling',[100+i-1 for i in tables['fall_larger']['values_before_terminator']],90),('harvesting',list(range(108,117)),450)]:
    # Include the entire moving envelope, not only the final fallen pose. Fixed
    # root offsets clipped standing crowns in the first draft review GIF.
    bounds={}
    for az in angles:
        coords=[]
        for sid in order:
            im,p=images[az,sid]
            coords.append((-im.width*p[0],-im.height*(1-p[1]),im.width*(1-p[0]),im.height*p[1]))
        bounds[az]=(math.floor(min(c[0] for c in coords)),math.floor(min(c[1] for c in coords)),math.ceil(max(c[2] for c in coords)),math.ceil(max(c[3] for c in coords)))
    cellw=max(b[2]-b[0] for b in bounds.values())+24
    top=min(b[1] for b in bounds.values());bottom=max(b[3] for b in bounds.values())
    cellh=bottom-top+90
    frames=[]
    for sid in order:
        canvas=Image.new('RGBA',(cellw*4,cellh),(112,108,86,255));d=ImageDraw.Draw(canvas);d.text((10,10),f'{kind}: all 4 native views; preview timing, live timing pending',fill='white',font=font)
        for col,az in enumerate(angles):
            im,pivot=images[az,sid];b=bounds[az];root=(col*cellw+12-b[0],70-top)
            assert root[0]-im.width*pivot[0]>=col*cellw and root[0]+im.width*(1-pivot[0])<=(col+1)*cellw
            assert root[1]-im.height*(1-pivot[1])>=70 and root[1]+im.height*pivot[1]<=cellh
            paste_root(canvas,im,pivot,root);d.text((col*cellw+10,40),f'{az} degrees',fill='white',font=small)
        frames.append(canvas.convert('RGB').quantize(colors=160))
    durations=[duration]*len(frames)
    if kind=='felling':durations[-1]=1000
    frames[0].save(REVIEW/(kind+'.gif'),save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=2)
    if kind=='wind':
        # Two native-size view pairs stay small enough for author review on a
        # phone. Four-view version remains available beside them.
        for label,left in [('front',0),('rear',2*cellw)]:
            pair=[f.crop((left,0,left+2*cellw,cellh)) for f in frames]
            pair[0].save(REVIEW/('wind_'+label+'.gif'),save_all=True,append_images=pair[1:],duration=durations,loop=0,optimize=True,disposal=2)
summary={'status':'PROPOSED','frames':592,'checks':checks,'source_sha256':model['scene_sha256'],'native_contract':json.loads((OUT/'native_contract.json').read_text())['resources_sha256']}
(OUT/'checks.json').write_text(json.dumps(summary,indent=2)+'\n')
print('OAK_PACKAGE_OK',json.dumps(checks))
