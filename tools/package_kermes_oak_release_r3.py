"""Export approved R3 with unchanged R1 lifecycle and private dense fall sprites."""
from pathlib import Path
import hashlib,json,math,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
OUT=ROOT/'art/kermes_oak/release/r3';PACKAGE=OUT/'package'
freeze=json.loads((OUT/'FINAL.json').read_text());assert freeze['state']=='FINAL'
model=json.loads((ROOT/'work/kermes_oak_r3/manifest.json').read_text());check(model)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ROOT/freeze['scene'])==freeze['scene_sha256']==model['scene_sha256']
assert sha(ROOT/'art/kermes_oak/review/r3/files.json')==freeze['review_receipts_sha256']
PACKAGE.mkdir(exist_ok=False)
old=json.loads((ROOT/'work/kermes_oak_r1/review/render_metadata.json').read_text())
new=json.loads((ROOT/'work/kermes_oak_r3/review/render_metadata.json').read_text())
assert not old['pilot'] and not new['pilot'] and len(new['frames'])==196
assert new['scene_sha256']==freeze['scene_sha256']
stages=('sapling','young','medium','mature');bands=('mature','medium','young','sapling')
rows=['# LandscapeThemes trees/1; frame IDs 0-based; images native 1-based']
extra=['# LandscapeThemes falls/1; frame = stage-band * 49 + half-pose sample']
checks=[];preserved=0

def crop(meta,name,stage):
    info=meta['frames'][name];sheet=Image.open(ROOT/meta['raw_directory']/name).convert('RGBA')
    i=stages.index(stage);im=sheet.crop((i*512,0,(i+1)*512,768))
    b=im.getchannel('A').getbbox();assert b and 0<b[0]<b[2]<512 and 0<b[1]<b[3]<768
    rx,ry=info['roots_in_512px_cell'][stage]
    left=math.floor(min(b[0],rx))-3;top=math.floor(min(b[1],ry))-3
    right=math.ceil(max(b[2],rx))+3;bottom=math.ceil(max(b[3],ry))+3
    assert left>=0 and top>=0 and right<=512 and bottom<=768
    im=im.crop((left,top,right,bottom));pivot=((rx-left)/im.width,1-(ry-top)/im.height)
    assert all(0<=v<=1 for v in pivot)
    return im,pivot

def pack(items,angle,name,table):
    width=2048;x=y=3;rh=0
    for item in sorted(items,key=lambda i:-i['im'].height):
        w,h=item['im'].size
        if x+w+3>width:x=3;y+=rh+3;rh=0
        item['xy']=(x,y);x+=w+3;rh=max(rh,h)
    height=math.ceil((y+rh+3)/4)*4;atlas=Image.new('RGBA',(width,height));frames=[]
    for item in sorted(items,key=lambda i:i['id']):
        x,y=item['xy'];im=item['im'];px,py=item['pivot'];sid=item['id'];atlas.paste(im,(x,y))
        assert atlas.crop((x,y,x+im.width,y+im.height)).tobytes()==im.tobytes()
        rel=f'kermes01/view{angle}/{name}.png'
        table.append('\t'.join(map(str,('kermes01',70,sid,rel,x,height-y-im.height,im.width,im.height,px,py,64,'Plain',angle))))
        frames.append({'id':sid,'rect':[x,height-y-im.height,im.width,im.height],'pivot':[px,py],'rgba_sha256':hashlib.sha256(im.tobytes()).hexdigest()})
    dest=PACKAGE/f'kermes01/view{angle}';dest.mkdir(parents=True,exist_ok=True)
    atlas.save(dest/(name+'.png'))
    (dest/(name+'.json')).write_text(json.dumps({'frames':frames,'view':angle,'ppu':64},indent=2)+'\n',encoding='utf-8')
    checks.append({'view':angle,'kind':name,'frames':len(items),'sha256':sha(dest/(name+'.png')),'unscaled_exact_pixels':True})

for angle in (45,135,225,315):
    items=[]
    for spec in model['frames']:
        if spec['mode']=='fall':
            if 'harvest_index' in spec:step=48
            else:
                start={'mature':100,'medium':117,'young':129,'sapling':139}[spec['stage']]
                indices=[0,12,24,34,40,48] if spec['stage']=='sapling' else [0,12,18,24,30,34,40,48]
                step=indices[spec['id']-start]
            im,pivot=crop(new,f'fall_a{angle}_{step:02d}.png',spec['stage'])
        else:
            candidates=[name for name,m in old['frames'].items() if m['azimuth']==angle and m['modes'][spec['stage']]==spec['mode'] and (m['poses'][spec['stage']]==spec['pose'] or spec['mode']=='stump')]
            assert candidates,(angle,spec)
            im,pivot=crop(old,candidates[0],spec['stage']);preserved+=1
        items.append({'id':spec['id'],'im':im,'pivot':pivot})
    assert len(items)==148
    pack(items,angle,'atlas',rows)
    items=[]
    for band,stage in enumerate(bands):
        for step in range(49):
            im,pivot=crop(new,f'fall_a{angle}_{step:02d}.png',stage)
            items.append({'id':band*49+step,'im':im,'pivot':pivot})
    pack(items,angle,'fall_atlas',extra)
(PACKAGE/'trees.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')
(PACKAGE/'falls.tsv').write_text('\n'.join(extra)+'\n',encoding='utf-8')
credits=(ROOT/'art/kermes_oak/candidate/r1/CREDITS.txt').read_text(encoding='utf-8')
(PACKAGE/'CREDITS.txt').write_text(credits+'\nAdditional changes: softer eased ground contact/recoil, 49 fall samples per age/view.\n',encoding='utf-8')
manifest={'schema':'landscape_theme_trees/1','status':'RENDERED approved R3; live QA pending','source_scene_sha256':freeze['scene_sha256'],'native_frames':592,'extra_fall_frames':784,'variants':[{'name':'kermes01','gm':70,'frames':592}],'checks':checks,'unchanged_r1_crops':preserved,'input_sha256':model['input_sha256'],'export_recipe_sha256':sha(Path(__file__)), 'files':{p.relative_to(PACKAGE).as_posix():sha(p) for p in PACKAGE.rglob('*') if p.is_file()}}
(PACKAGE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('APPROVED_OAK_PACKAGE',592,784,preserved)
