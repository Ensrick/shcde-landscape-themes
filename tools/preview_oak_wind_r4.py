"""Native-pixel, root-aligned wind review; native playback order, illustrative timing."""
from pathlib import Path
import json, math, hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/kermes_oak_wind_r4'
REVIEW=ROOT/'art/kermes_oak/review/wind_r4'
REVIEW.mkdir(parents=True,exist_ok=True)
model=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
checks=json.loads((OUT/'checks.json').read_text(encoding='utf-8'))
meta=json.loads((OUT/'review/render_metadata.json').read_text(encoding='utf-8'))
assert checks['pass'] and checks['scene_sha256']==model['scene_sha256']==meta['scene_sha256']
assert len(meta['frames'])==100
tables=json.loads((REVIEW/'native_tables.json').read_text(encoding='utf-8'))['tables']
font_path=Path('C:/Windows/Fonts/arial.ttf')
font=ImageFont.truetype(str(font_path),16) if font_path.exists() else ImageFont.load_default()
small=ImageFont.truetype(str(font_path),13) if font_path.exists() else ImageFont.load_default()
BG=(159,151,116,255)
images={}
metas={'R4':meta, 'Installed wind':json.loads((ROOT/'art/kermes_oak/review/r1/render_metadata.json').read_text(encoding='utf-8'))}
for label,m in metas.items():
    for az in (45,135,225,315):
        for pose in range(1,26):
            name=f'wind_a{az}_{pose:02d}.png'
            info=m['frames'][name]
            sheet=Image.open(ROOT/m['raw_directory']/name).convert('RGBA')
            for i,stage in enumerate(('sapling','young','medium','mature')):
                cell=sheet.crop((512*i,0,512*(i+1),768))
                b=cell.getchannel('A').getbbox()
                assert b and 0<b[0]<b[2]<512 and 0<b[1]<b[3]<768,(name,stage,'clipping')
                root=info['roots_in_512px_cell'][stage]
                box=(math.floor(min(b[0],root[0]))-2,math.floor(min(b[1],root[1]))-2,
                     math.ceil(max(b[2],root[0]))+2,math.ceil(max(b[3],root[1]))+2)
                images[label,stage,az,pose]=(cell.crop(box),(root[0]-box[0],root[1]-box[1]))

def envelopes(items):
    bounds={}
    for item in items:
        boxes=[]
        for pose in range(1,26):
            im,p=images[(*item,pose)]
            boxes.append((-p[0],-p[1],im.width-p[0],im.height-p[1]))
        bounds[item]=(math.floor(min(b[0] for b in boxes)),math.floor(min(b[1] for b in boxes)),
                      math.ceil(max(b[2] for b in boxes)),math.ceil(max(b[3] for b in boxes)))
    return bounds

def panels(items,title):
    bounds=envelopes(items)
    cw=max(b[2]-b[0] for b in bounds.values())+24
    top=min(b[1] for b in bounds.values()); bottom=max(b[3] for b in bounds.values())
    frames=[]
    for pose in range(1,26):
        canvas=Image.new('RGBA',(cw*len(items),bottom-top+110),BG)
        d=ImageDraw.Draw(canvas)
        d.text((10,8),title,font=font,fill=(30,35,27))
        for col,item in enumerate(items):
            d.text((col*cw+10,34),f'{item[0]} {item[1]} {item[2]} deg',font=small,fill=(30,35,27))
            im,p=images[(*item,pose)]
            root=(col*cw+12-bounds[item][0],70-top)
            xy=(round(root[0]-p[0]),round(root[1]-p[1]))
            assert xy[0]>=0 and xy[1]>=0 and xy[0]+im.width<=canvas.width and xy[1]+im.height<=canvas.height
            canvas.alpha_composite(im,xy)
        d.text((10,canvas.height-25),f'Excursion pose {pose}/25 | native pixels; roots aligned; timing illustrative',font=small,fill=(30,35,27))
        frames.append(canvas.convert('RGB'))
    return frames

def save_gif(name,frames,order):
    # Shared palette avoids frame-to-frame quantization flicker.
    palette_source=Image.new('RGB',(frames[0].width,frames[0].height*5))
    for i,p in enumerate((0,6,12,18,24)):palette_source.paste(frames[p],(0,i*frames[0].height))
    pal=palette_source.quantize(colors=250,method=Image.Quantize.MEDIANCUT)
    seq=[frames[p-1].quantize(palette=pal,dither=Image.Dither.NONE) for p in order]
    seq[0].save(REVIEW/name,save_all=True,append_images=seq[1:],loop=0,duration=100,disposal=2,optimize=False)
    im=Image.open(REVIEW/name);im.seek(0);first=im.convert('RGB').tobytes();im.seek(im.n_frames-1)
    assert first==im.convert('RGB').tobytes(),name

four=panels([('R4','mature',a) for a in (45,135,225,315)],'Oak: authored forest wind / four map rotations')
for kind in ('normal','gust'):
    save_gif('wind_'+kind+'_four_views.gif',four,tables['standing_'+kind]['values_before_terminator'])
growth=panels([('R4',s,45) for s in ('sapling','young','medium','mature')],'Oak: authored wind / all four growth stages')
save_gif('wind_all_growth.gif',growth,tables['standing_normal']['values_before_terminator'])
comparison=panels([('Installed wind','mature',45),('R4','mature',45)],'Installed donor wind / proposed forest-authored wind')
save_gif('wind_before_after.gif',comparison,tables['standing_gust']['values_before_terminator'])
four[12].save(REVIEW/'four_views.png')
growth[12].save(REVIEW/'all_growth.png')
comparison[12].save(REVIEW/'before_after.png')
# Every excursion is inspectable without relying on a GIF player's first frame.
single=panels([('R4','mature',45)],'Oak wind')
cw,ch=single[0].size
board=Image.new('RGB',(cw*5,ch*5),BG[:3])
for i,im in enumerate(single):board.paste(im,((i%5)*cw,(i//5)*ch))
board.save(REVIEW/'all_25_poses.png')
record={'state':'PROPOSED','scene_sha256':model['scene_sha256'],
        'base_scene_sha256':model['wind_r4']['base_scene_sha256'],
        'render_recipe_sha256':meta['render_recipe_sha256'],
        'preview_recipe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'rendered_rows':100,'age_facing_poses':400,'image_resampling':False,
        'pixels_per_m':meta['pixels_per_m'],'gif_step_ms':100,'live_game_timing_verified':False,
        'normal_order':tables['standing_normal']['values_before_terminator'],
        'gust_order':tables['standing_gust']['values_before_terminator'],
        'outputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in REVIEW.iterdir() if p.suffix in ('.gif','.png')}}
(REVIEW/'review.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print('OAK_WIND_REVIEW_READY',record['outputs'])
