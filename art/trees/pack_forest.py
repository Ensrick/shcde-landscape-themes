"""Crop on fixed ground anchors and stage four complete 148-frame tree atlases.

Colour atlases explicitly use Plain while native foliage-palette mask semantics
remain unverified. The model-authored leaf coverage is a separate diagnostic file.
No installed Override directory is written.
"""
from pathlib import Path
import argparse,json,math,hashlib
from PIL import Image
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--tree',required=True);p.add_argument('--round',default='forest_r1');args=p.parse_args()
tree=args.tree;review=HERE/f'review/{args.round}/{tree}';raw=review/'_frames'
model=json.loads((HERE/f'candidates/{args.round}/{tree}/manifest.json').read_text())
meta=json.loads((review/'render_metadata.json').read_text())
assert meta['scene_sha256']==model['scene_sha256'],'Stale render scene'
stages=('sapling','young','medium','mature');group='tree_birch' if tree.startswith('pine') else 'tree_pine'
result={'tree':tree,'group':group,'scene_sha256':model['scene_sha256'],'views':{},'status':'staged Plain-material art; not installed; foliage-palette conversion and shadows pending'}
def choose(spec,az):
    matches=[]
    for name,m in meta['frames'].items():
        if m['azimuth']==az and m['modes'][spec['stage']]==spec['mode'] and m['poses'][spec['stage']]==spec['pose']:
            matches.append((name,m))
    # Stump is static; the standalone helper requests frame 13 whereas harvest
    # asks for 24. Either camera-aligned stump picture is identical geometry.
    if not matches and spec['mode']=='stump':
        for name,m in meta['frames'].items():
            if m['azimuth']==az and m['modes'][spec['stage']]=='stump':matches.append((name,m))
    assert matches,(tree,spec,az,'missing rendered state')
    return matches[0]
for az in (45,135,225,315):
    out=HERE/f'staging/{args.round}/{tree}/view{az}/{group}';out.mkdir(parents=True,exist_ok=True)
    images=[]
    for spec in model['frames']:
        name,m=choose(spec,az);column=stages.index(spec['stage']);cell=(column*512,0,(column+1)*512,768)
        color=Image.open(raw/name).convert('RGBA').crop(cell)
        mask=Image.open(raw/(Path(name).stem+'_leaf.png')).convert('RGBA').crop(cell)
        box=color.getchannel('A').getbbox();assert box,(tree,spec,'empty crop')
        assert box[0]>0 and box[2]<512 and box[1]>0 and box[3]<768,(tree,spec,az,'cell clipping',box)
        rx,ry=m['roots_in_512px_cell'][spec['stage']]
        left=max(0,math.floor(min(box[0],rx))-3);top=max(0,math.floor(min(box[1],ry))-3)
        right=min(512,math.ceil(max(box[2],rx))+3);bottom=min(768,math.ceil(max(box[3],ry))+3)
        crop=(left,top,right,bottom);color=color.crop(crop);mask=mask.crop(crop)
        pivot=((rx-left)/color.width,1-(ry-top)/color.height)
        assert all(0<=v<=1 for v in pivot)
        images.append({'spec':spec,'color':color,'mask':mask,'pivot':pivot,'source':name})
    width=2048;pad=3;x=pad;y=pad;rowh=0
    for item in sorted(images,key=lambda i:-i['color'].height):
        w,h=item['color'].size
        if x+w+pad>width:x=pad;y+=rowh+pad;rowh=0
        item['xy']=(x,y);x+=w+pad;rowh=max(rowh,h)
    height=math.ceil((y+rowh+pad)/4)*4
    atlas=Image.new('RGBA',(width,height));maskatlas=Image.new('RGBA',(width,height))
    frames=[];proof=[]
    for item in images:
        x,y=item['xy'];im=item['color'];atlas.paste(im,(x,y));maskatlas.paste(item['mask'],(x,y))
        # PNG is top-left indexed; Unity atlas rectangle is bottom-left indexed.
        frames.append({'name':f"{group}-{item['spec']['id']}",'rect':{'x':x,'y':height-y-im.height,'w':im.width,'h':im.height},'pivot':{'x':item['pivot'][0],'y':item['pivot'][1]}})
        proof.append({'id':item['spec']['id'],'source':item['source'],'size':im.size,'pivot':item['pivot']})
    atlas.save(out/'atlas.png');maskatlas.save(out/'atlas_leaf_coverage.png')
    (out/'atlas.json').write_text(json.dumps({'pixelsPerUnit':64,'material':'Plain','frames':frames},indent=2),encoding='utf-8')
    # Reopen the result, extract every rectangle using the saved metadata, and
    # compare the pixels. This catches origin inversion and packing overlap.
    packed=Image.open(out/'atlas.png').convert('RGBA')
    packedmask=Image.open(out/'atlas_leaf_coverage.png').convert('RGBA')
    for item,frame in zip(images,frames):
        r=frame['rect'];crop=(r['x'],height-r['y']-r['h'],r['x']+r['w'],height-r['y'])
        assert packed.crop(crop).tobytes()==item['color'].tobytes(),'Atlas pixel mismatch'
        assert packedmask.crop(crop).tobytes()==item['mask'].tobytes(),'Coverage atlas pixel mismatch'
    result['views'][str(az)]={'frames':len(frames),'atlas_size':[width,height],'proof':proof,'files_sha256':{name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in ('atlas.png','atlas.json','atlas_leaf_coverage.png')}}
(HERE/f'staging/{args.round}/{tree}/checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('FOREST_PACKED',tree,'4 x 148 = 592 anchored sprites',flush=True)
