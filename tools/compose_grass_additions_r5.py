"""Solid blade downsampling and continuous patch review with fixed ground anchors."""
from pathlib import Path
import json,sys,shutil,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_additions_r5';PAD=32;SIDE=32;BOTTOM=16
def padded_base(row):
    im=Image.open(ROOT/row['source']).convert('RGBA')
    out=Image.new('RGBA',(im.width+SIDE*2,im.height+PAD+BOTTOM));out.alpha_composite(im,(SIDE,PAD));return out
def resolve_blades(raw,size):
    # Area averaging makes subpixel ribbons transparent. Preserve a genuine
    # blade sample from each supersampled pixel block instead of blurring it.
    w,h=size;a=np.array(raw.convert('RGBA'));assert a.shape[:2]==(h*4,w*4)
    blocks=a.reshape(h,4,w,4,4).transpose(0,2,1,3,4).reshape(h,w,16,4)
    alpha=blocks[:,:,:,3];winner=alpha.argmax(axis=2)
    best=np.take_along_axis(blocks,winner[:,:,None,None],axis=2)[:,:,0,:].copy()
    peak=alpha.max(axis=2).astype(float)
    best[:,:,3]=np.where(peak>=160,255,0).astype(np.uint8)
    # Alpha-normalized colour sharpening avoids black transparent-edge halos.
    rgb=best[:,:,:3].astype(float);opacity=best[:,:,3].astype(float)/255
    blurred_alpha=np.array(Image.fromarray(best[:,:,3]).filter(ImageFilter.GaussianBlur(.45))).astype(float)/255
    premul=Image.fromarray(np.clip(rgb*opacity[:,:,None],0,255).astype(np.uint8))
    blurred=np.array(premul.filter(ImageFilter.GaussianBlur(.45))).astype(float)/np.maximum(blurred_alpha[:,:,None],1/255)
    best[:,:,:3]=np.clip(rgb+(rgb-blurred)*1.25,0,255).astype(np.uint8)
    best[best[:,:,3]==0,:3]=0
    return Image.fromarray(best)
source=ROOT/'tools/compose_grass_additions_r1.py'
code=source.read_text(encoding='utf-8').rsplit("if __name__=='__main__':main()",1)[0]
for old,new in (('work/grass_additions_r1','work/grass_additions_r5'),('work/oasis_harmony_r2','work/oasis_harmony_r3')):
    assert old in code;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
if '--prepare' in sys.argv:
    main();path=OUT/'plan.json';plan=json.loads(path.read_text());plan['families']={'oasis':plan['families']['oasis']}
    for row in plan['families']['oasis']['rows']:
        row['source_size']=list(row['size']);row['source_pivot']=list(row['pivot'])
        row['size'][0]+=SIDE*2;row['size'][1]+=PAD+BOTTOM
        row['pivot'][0]=(row['source_pivot'][0]*row['source_size'][0]+SIDE)/row['size'][0]
        row['pivot'][1]=(row['source_pivot'][1]*row['source_size'][1]+BOTTOM)/row['size'][1]
    path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
elif '--calibrate' in sys.argv:main()
else:
    plan=json.loads((OUT/'plan.json').read_text());family=plan['families']['oasis'];recipe=json.loads((OUT/'render_recipe.json').read_text())
    assert recipe['complete'];assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in recipe['source_hashes'].items())
    lookup={r['id']:r for r in family['rows']};coverage=[];solid=[];colours=[];changed=[];tips=[];counts=[];clipped=[]
    for row in family['rows']:
        assert hashlib.sha256((ROOT/row['source']).read_bytes()).hexdigest()==row['source_sha256']
        base=padded_base(row);native=np.array(base)
        raw=Image.open(OUT/f"renders/oasis/{row['id']}.png").convert('RGBA')
        raw_alpha=np.array(raw)[:,:,3]
        if max(raw_alpha[0,:].max(),raw_alpha[-1,:].max(),raw_alpha[:,0].max(),raw_alpha[:,-1].max())>0:clipped.append(row['id'])
        layer=resolve_blades(raw,tuple(row['size']));a=np.array(layer)
        merged=Image.alpha_composite(base,layer);combined=np.array(merged)
        assert np.all(combined[:,:,3]>=native[:,:,3])
        assert np.array_equal(native[a[:,:,3]==0],combined[a[:,:,3]==0])
        assert abs(row['pivot'][0]*row['size'][0]-SIDE-row['source_pivot'][0]*row['source_size'][0])<1e-9
        assert abs(row['pivot'][1]*row['size'][1]-BOTTOM-row['source_pivot'][1]*row['source_size'][1])<1e-9
        dest=OUT/f"frames/oasis/{row['id']:04d}.png";dest.parent.mkdir(parents=True,exist_ok=True);merged.save(dest)
        denom=(native[:,:,3]>250).sum();coverage.append(a[:,:,3].sum()/255/denom)
        colours.append(a[a[:,:,3]>150,:3]);solid.append(float((a[:,:,3]>250).sum()/max(1,(a[:,:,3]>0).sum())))
        changed.append(float(((np.abs(combined[:,:,:3].astype(float)-native[:,:,:3])>8).any(axis=2)&(native[:,:,3]>250)).sum()/denom))
        tips.append(int(((native[:,:,3]==0)&(combined[:,:,3]>20)).sum()))
        counts.append(sum(p['id']==row['id'] and p['height_px']>0 for p in recipe['placements']))
    rgb=np.concatenate(colours).astype(float);delta=rgb.mean(axis=0)-np.array(family['target_mean_srgb'])
    heights=[p['height_px'] for p in recipe['placements'] if p['height_px']>0]
    boundary_roots=sum(min(p['root'][0],1-p['root'][0],p['root'][1],1-p['root'][1])<.08 for p in recipe['placements'] if p['height_px']>0)
    checks={'oasis':{'frames':len(lookup),'ground_anchor_identical':True,'base_alpha_retained':True,
        'mean_added_alpha_area_vs_ground':float(np.mean(coverage)),'mean_opaque_blade_fraction':float(np.mean(solid)),
        'mean_visibly_changed_base_fraction':float(np.mean(changed)),'mean_new_silhouette_pixels':float(np.mean(tips)),
        'mean_rgb_delta':delta.tolist(),'height_range_native_px':[min(heights),max(heights)],
        'clump_count_per_tile_range':[min(counts),max(counts)],'clumps_total':sum(counts),
        'scatter_patch_size':4,'periodic_scatter':True,'no_tile_inset':True,
        'roots_within_08m_of_tile_boundary':boundary_roots,'raw_frames_touching_canvas_edge':clipped}}
    assert max(abs(delta))<20,'Colour drift';assert np.mean(solid)>.7,'Blades remain mostly transparent'
    assert max(heights)<24 and min(heights)>8;assert min(counts)>=6 and max(counts)<=19
    assert boundary_roots>150;assert not clipped,'Blade silhouette cropped by canvas'
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGBA',(1120,875),BG);d=ImageDraw.Draw(board)
    d.text((18,10),'Oasis — lower height, solid sharp blades, continuous edge coverage',font=font,fill='white')
    oldplan=json.loads((ROOT/'work/grass_additions_r4/plan.json').read_text())['families']['oasis']
    oldlookup={r['id']:r for r in oldplan['rows']}
    for col,label in enumerate(('Previous — too tall and soft','Proposed — 40% height, crisp blade pixels')):
        field=Image.new('RGBA',(544,340),BG)
        for r,c in order(8):
            off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sid=457+off
            meta=oldlookup[sid] if col==0 else lookup[sid]
            path=ROOT/f'work/grass_additions_r4/frames/oasis/{sid:04d}.png' if col==0 else OUT/f'frames/oasis/{sid:04d}.png'
            im=Image.open(path).convert('RGBA');px,py=meta['pivot']
            xy=(round(272+(c-r)*32-im.width*px),round(60+(r+c)*16-im.height*(1-py)))
            field.alpha_composite(im,xy)
        d.text((col*560+18,43),label,font=small,fill='white');board.alpha_composite(field,(col*560+8,70))
    row=family['rows'][16];sid=row['id']
    for col,label in enumerate(('Previous — native pixels enlarged','Proposed — native pixels enlarged')):
        path=ROOT/f'work/grass_additions_r4/frames/oasis/{sid:04d}.png' if col==0 else OUT/f'frames/oasis/{sid:04d}.png'
        im=Image.open(path).convert('RGBA');bbox=im.getbbox();im=im.crop(bbox)
        im=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
        d.text((col*560+18,455),label,font=small,fill='white');board.alpha_composite(im,(col*560+max(8,(544-im.width)//2),825-im.height))
    d.text((18,846),'PROPOSED — flat ground preserved; patch-wide scattered roots; foliage crosses tile edges; not installed.',font=small,fill='white')
    board.convert('RGB').save(OUT/'crisp_continuous_vegetation_comparison.png')
    dest=Path.home()/'Downloads/Byzantine Grass Additions R5';dest.mkdir(exist_ok=True)
    shutil.copy2(OUT/'crisp_continuous_vegetation_comparison.png',dest/'crisp_continuous_vegetation_comparison.png')
    print(json.dumps(checks,indent=2))
