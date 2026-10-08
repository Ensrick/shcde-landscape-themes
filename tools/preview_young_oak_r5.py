"""Native-pixel, root-aligned wind review; native playback order, illustrative timing."""
from pathlib import Path
import json, math, hashlib, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/kermes_oak_young_r5'
REVIEW=ROOT/'art/kermes_oak/review/young_canopy_r5'
REVIEW.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check as provenance_check
model=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
final_provenance=provenance_check(model)
checks=json.loads((OUT/'checks.json').read_text(encoding='utf-8'))
meta=json.loads((OUT/'review/render_metadata.json').read_text(encoding='utf-8'))
assert checks['pass'] and checks['scene_sha256']==model['scene_sha256']==meta['scene_sha256']
assert len(meta['frames'])==100
tables=json.loads((ROOT/'art/kermes_oak/review/wind_r4/native_tables.json').read_text(encoding='utf-8'))['tables']
font_path=Path('C:/Windows/Fonts/arial.ttf')
font=ImageFont.truetype(str(font_path),16) if font_path.exists() else ImageFont.load_default()
small=ImageFont.truetype(str(font_path),13) if font_path.exists() else ImageFont.load_default()
BG=(159,151,116,255)
images={}
metas={'R5':meta, 'R4':json.loads((ROOT/'art/kermes_oak/review/wind_r4/render_metadata.json').read_text(encoding='utf-8'))}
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

def save_gif(name,frames,order,duration=100):
    # Shared palette avoids frame-to-frame quantization flicker.
    palette_source=Image.new('RGB',(frames[0].width,frames[0].height*5))
    for i,p in enumerate((0,6,12,18,24)):palette_source.paste(frames[p],(0,i*frames[0].height))
    pal=palette_source.quantize(colors=250,method=Image.Quantize.MEDIANCUT)
    seq=[frames[p-1].quantize(palette=pal,dither=Image.Dither.NONE) for p in order]
    seq[0].save(REVIEW/name,save_all=True,append_images=seq[1:],loop=0,duration=duration,disposal=2,optimize=False)
    im=Image.open(REVIEW/name);im.seek(0);first=im.convert('RGB').tobytes();im.seek(im.n_frames-1)
    assert first==im.convert('RGB').tobytes(),name


four=panels([('R5','mature',a) for a in (45,135,225,315)],'Oak mature canopy retained')
growth=panels([('R5',s,45) for s in ('sapling','young','medium','mature')],'Oak: progressively developed branches / four growth stages')
save_gif('growth_wind_normal.gif',growth,tables['standing_normal']['values_before_terminator'])
save_gif('growth_wind_gust.gif',growth,tables['standing_gust']['values_before_terminator'],140)
growth[12].save(REVIEW/'growth_front.png')
for az in (135,225,315):
    panels([('R5',s,az) for s in ('sapling','young','medium','mature')],f'Developmental crowns / {az} degrees')[12].save(REVIEW/f'growth_a{az}.png')
comparison=panels([('R4','sapling',45),('R5','sapling',45),('R4','young',45),('R5','young',45)],'Before / branch development, with identical camera and scale')
comparison[12].save(REVIEW/'before_after.png')
save_gif('before_after_wind.gif',comparison,tables['standing_normal']['values_before_terminator'])
single=panels([('R5','sapling',45),('R5','young',45)],'Young canopy motion')
cw,ch=single[0].size
board=Image.new('RGB',(cw*5,ch*5),BG[:3])
for i,im in enumerate(single):board.paste(im,((i%5)*cw,(i//5)*ch))
board.save(REVIEW/'young_all_25_poses.png')
# Keep the full-scene alpha/pivot gate; RGB can receive light bounced from
# the changing younger crowns. Isolate mature at the same camera/light to
# make all 100 RGBA preservation comparisons meaningful and deterministic.
isolation=json.loads((OUT/'mature_isolation_metadata.json').read_text(encoding='utf-8'))
assert isolation['renders']['R5']['scene_sha256']==model['scene_sha256']
assert isolation['renders']['R4']['scene_sha256']==model['age_r5']['base_scene_sha256']
isolation_rows=[]
for az in (45,135,225,315):
    for pose in range(1,26):
        a,pa=images['R4','mature',az,pose];b,pb=images['R5','mature',az,pose]
        assert a.size==b.size and a.getchannel('A').tobytes()==b.getchannel('A').tobytes() and all(abs(x-y)<1e-5 for x,y in zip(pa,pb)),(az,pose,'Mature alpha/pivot changed')
        name=f'isolated_a{az}_{pose:02d}.png'
        pair=[]
        for label in ('R4','R5'):
            m=isolation['renders'][label]
            pair.append(Image.open(ROOT/m['raw_directory']/name).convert('RGBA'))
        assert pair[0].size==pair[1].size
        diff=ImageChops.difference(*pair)
        extrema=diff.getextrema();maximum=max(b for a,b in extrema)
        changed=sum(any(pixel) for pixel in diff.getdata())
        active=sum(pixel[3]>0 for pixel in pair[0].getdata())
        # One final 8-bit quantization step on fewer than0.01% active pixels.
        # Exact equality remains reported honestly; no replacement/resampling.
        assert maximum<=1 and changed<=active*.0001,(az,pose,'Mature difference exceeds rounding guard')
        isolation_rows.append({'azimuth':az,'pose':pose,'maximum_byte_delta':maximum,'changed_pixels':changed,'active_pixels':active,'byte_identical':maximum==0})
record={'state':'PROPOSED','scene_sha256':model['scene_sha256'],
        'base_scene_sha256':model['age_r5']['base_scene_sha256'],
        'render_recipe_sha256':meta['render_recipe_sha256'],
        'preview_recipe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'rendered_rows':100,'age_facing_poses':400,'image_resampling':False,
        'pixels_per_m':meta['pixels_per_m'],'normal_preview_step_ms':100,'gust_preview_step_ms':140,
        'live_game_timing_verified':False,'mature_100_isolated_within_one_byte_rounding_guard':True,
        'mature_100_isolated_sprites_pixel_identical':all(row['byte_identical'] for row in isolation_rows),
        'isolated_mature_checks':isolation_rows,'final_provenance':final_provenance,
        'mature_100_full_scene_alpha_pivots_identical':True,'full_scene_rgb_identical':False,
        'mature_isolation_recipe_sha256':isolation['recipe_sha256'],
        'outputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in REVIEW.iterdir() if p.suffix in ('.gif','.png')}}
(REVIEW/'review.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print('OAK_DEVELOPMENT_REVIEW_READY',record['outputs'])
