"""Prepare, calibrate and review a progressively sparse dry-grass family."""
from pathlib import Path
import argparse,json,hashlib,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_gradient_r7';OUT.mkdir(parents=True,exist_ok=True)
Y=np.array([.2126,.7152,.0722]);BG=(72,76,62,255)
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def linear(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):return np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
ref=ROOT/'tools/compose_grass_additions_r5.py';helpers={'__file__':str(ref),'__name__':'grass_helpers'}
exec(compile(ref.read_text(encoding='utf-8').split("\nsource=ROOT/'tools/compose_grass_additions_r1.py'")[0],str(ref),'exec'),helpers)
resolve_blades=helpers['resolve_blades'];padded_base=helpers['padded_base']
PAD=32;SIDE=32;BOTTOM=16
def diamond(h):
    m=np.zeros((h,64),bool)
    for j in range(32):
        w=4*(j+1) if j<16 else 4*(32-j);m[h-1-j,32-w//2:32+w//2]=True
    return m
def prepare_soil():
    recipe=json.loads((OUT/'soil_recipe.json').read_text());assert recipe['complete']
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in recipe['source_hashes'].items())
    targets=[];raw_pixels=[];images={};baseline=ROOT/'work/custom_grass_sparse_r7'
    for r in recipe['frames']:
        sid=r['id'];old=np.array(Image.open(baseline/f'tile_land_macros/{sid}.png').convert('RGBA'))
        grass=np.array(Image.open(baseline/f'grass_only/{sid}.png').convert('RGBA').resize((64,old.shape[0]),Image.Resampling.BOX))[:,:,3]
        mask=diamond(old.shape[0]);targets.append(old[(old[:,:,3]>250)&(grass<16),:3])
        im=Image.open(OUT/f'soil_raw/{sid}.png').convert('RGBA').resize((64,old.shape[0]),Image.Resampling.LANCZOS)
        a=np.array(im);rgb=a[:,:,:3].astype(float)/255;lum=rgb@np.array([.299,.587,.114])
        rgb=np.clip(lum[:,:,None]+.85*(rgb-lum[:,:,None]),0,1)
        raw_pixels.append(rgb[mask]);images[sid]=(rgb,mask)
    target=np.concatenate(targets).astype(float)/255;raw=np.concatenate(raw_pixels)
    gain=linear(target).mean(axis=0)/linear(raw).mean(axis=0)
    soil_dir=OUT/'soil_native';soil_dir.mkdir(exist_ok=True);pixels=[]
    for sid,(rgb,mask) in images.items():
        rgb=np.clip(srgb(linear(rgb)*gain),0,1);a=np.zeros((*mask.shape,4),dtype=np.uint8)
        a[:,:,:3]=np.rint(rgb*255);a[:,:,3]=mask.astype(np.uint8)*255;a[~mask,:3]=0
        Image.fromarray(a).save(soil_dir/f'{sid:04d}.png');pixels.append(a[mask,:3])
    (OUT/'soil_finish_recipe.json').write_text(json.dumps({'baseline':'custom_grass_sparse_r7 ground pixels where old grass alpha <16',
        'target_mean_rgb':(target.mean(axis=0)*255).tolist(),'actual_mean_rgb':np.concatenate(pixels).mean(axis=0).tolist(),
        'linear_rgb_gain':gain.tolist(),'flat':True,'old_grass_removed':True,'all_ground_diamonds_opaque':True},indent=2),encoding='utf-8')
def prepare():
    prepare_soil();meta=json.loads((ROOT/'work/legacy_terrain/stronghold/inventory.json').read_text())['sprites']
    earthmeta=json.loads((ROOT/'work/custom_grass_sparse_r7/manifest.json').read_text())['files']['tile_land_macros']
    families={}
    for name,base,source_base,folder,count in (
        ('thick',1193,609,'work/landscape_tone_r7/terrain',64),
        ('thin',761,761,'work/landscape_tone_r7/terrain',48),
        ('earth',305,305,'work/grass_gradient_r7/soil_native',32)):
        rows=[];pixels=[]
        for offset in range(88,152):
            sid=base+offset;path=ROOT/folder/f'{sid:04d}.png';a=np.array(Image.open(path).convert('RGBA'))
            pixels.append(a[a[:,:,3]>250,:3].astype(float));w,h=a.shape[1],a.shape[0]
            if name=='earth':m=earthmeta[str(sid)];pivot=[m['pivotX'],m['pivotY']]
            else:pivot=meta[f'tile_land_macros/{source_base+offset}']['pivot']
            rows.append({'id':sid,'offset':offset,'source':str(path.relative_to(ROOT)),
                'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_size':[w,h],'source_pivot':pivot,
                'size':[w+SIDE*2,h+PAD+BOTTOM],'pivot':[(pivot[0]*w+SIDE)/(w+SIDE*2),(pivot[1]*h+BOTTOM)/(h+PAD+BOTTOM)]})
        surface_rgb=np.concatenate(pixels);rgb=surface_rgb
        if name=='earth':
            # Preserve the approved dry-brown plant shading, which is darker
            # than the pale soil. Matching soil RGB erased the sparse blades.
            grass_pixels=[];baseline=ROOT/'work/custom_grass_sparse_r7'
            for row in rows:
                sid=row['id'];old=Image.open(baseline/f'tile_land_macros/{sid}.png').convert('RGBA');a=np.array(old)
                grass=np.array(Image.open(baseline/f'grass_only/{sid}.png').convert('RGBA').resize(old.size,Image.Resampling.BOX))[:,:,3]
                grass_pixels.append(a[(a[:,:,3]>250)&(grass>96),:3].astype(float))
            rgb=np.concatenate(grass_pixels)
        lum=rgb@Y;palette=[]
        for q in (.10,.50,.90,.97):
            lo,hi=np.quantile(lum,[max(0,q-.03),min(1,q+.03)]);palette.append(np.median(rgb[(lum>=lo)&(lum<=hi)],axis=0).tolist())
        families[name]={'base':base,'rows':rows,'palette_srgb':palette,'target_mean_srgb':rgb.mean(axis=0).tolist(),
            'surface_mean_srgb':surface_rgb.mean(axis=0).tolist(),'palette_source':'approved Earth R7 grass pixels, alpha >96' if name=='earth' else 'base surface pixels',
            'clumps_per_patch':count,'include_groundcover':name!='earth'}
    (OUT/'plan.json').write_text(json.dumps({'state':'PROPOSED','families':families},indent=2),encoding='utf-8')
    print('GRADIENT_PREPARED',flush=True)
def calibrate():
    source=ROOT/'tools/compose_grass_additions_r1.py';code=source.read_text(encoding='utf-8').rsplit("if __name__=='__main__':main()",1)[0]
    code=code.replace('work/grass_additions_r1','work/grass_gradient_r7')
    scope={'__file__':str(source),'__name__':'gradient_calibration'};exec(compile(code,str(source),'exec'),scope);scope['main']()
def field(family,folder=None,base_only=False):
    im=Image.new('RGBA',(544,340),BG);lookup={r['id']:r for r in family['rows']}
    for r,c in order(8):
        off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sid=family['base']+off;row=lookup[sid]
        if base_only:tile=Image.open(ROOT/row['source']).convert('RGBA');px,py=row['source_pivot']
        else:tile=Image.open(folder/f'{sid:04d}.png').convert('RGBA');px,py=row['pivot']
        xy=(round(272+(c-r)*32-tile.width*px),round(60+(r+c)*16-tile.height*(1-py)));im.alpha_composite(tile,xy)
    return im
def finish():
    plan=json.loads((OUT/'plan.json').read_text());recipe=json.loads((OUT/'render_recipe.json').read_text());assert recipe['complete']
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in recipe['source_hashes'].items())
    checks={}
    for name,family in plan['families'].items():
        coverage=[];colours=[];counts=[];clipped=[];solid=[]
        for row in family['rows']:
            assert hashlib.sha256((ROOT/row['source']).read_bytes()).hexdigest()==row['source_sha256']
            base=padded_base(row);native=np.array(base);raw=Image.open(OUT/f"renders/{name}/{row['id']}.png").convert('RGBA');ra=np.array(raw)[:,:,3]
            if max(ra[0,:].max(),ra[-1,:].max(),ra[:,0].max(),ra[:,-1].max())>0:clipped.append(row['id'])
            layer=resolve_blades(raw,tuple(row['size']));a=np.array(layer);merged=Image.alpha_composite(base,layer);m=np.array(merged)
            assert np.all(m[:,:,3]>=native[:,:,3]) and np.array_equal(native[a[:,:,3]==0],m[a[:,:,3]==0])
            assert abs(row['pivot'][0]*row['size'][0]-SIDE-row['source_pivot'][0]*row['source_size'][0])<1e-9
            assert abs(row['pivot'][1]*row['size'][1]-BOTTOM-row['source_pivot'][1]*row['source_size'][1])<1e-9
            folder=OUT/f'frames/{name}';folder.mkdir(parents=True,exist_ok=True);merged.save(folder/f"{row['id']:04d}.png")
            coverage.append(float(a[:,:,3].sum()/255/(native[:,:,3]>250).sum()));colours.append(a[a[:,:,3]>150,:3])
            counts.append(sum(p['family']==name and p['id']==row['id'] and p['height_px']>0 for p in recipe['placements']))
            solid.append(float((a[:,:,3]>250).sum()/max(1,(a[:,:,3]>0).sum())))
        rgb=np.concatenate(colours).astype(float);delta=rgb.mean(axis=0)-np.array(family['target_mean_srgb'])
        heights=[p['height_px'] for p in recipe['placements'] if p['family']==name and p['height_px']>0]
        checks[name]={'frames':64,'clumps_total':sum(counts),'mean_clumps_per_tile':sum(counts)/64,'clumps_per_tile_range':[min(counts),max(counts)],
            'mean_added_alpha_area_vs_ground':float(np.mean(coverage)),'mean_rgb_delta':delta.tolist(),'height_range_native_px':[min(heights),max(heights)],
            'ground_anchors_unchanged':True,'base_alpha_retained':True,'untouched_base_pixels_retained':True,
            'opaque_added_fraction':float(np.mean(solid)),'raw_frames_touching_canvas_edge':clipped,
            'periodic_patch_scatter':True,'groundcover_visible':family['include_groundcover']}
        assert not clipped and min(counts)>0 and np.mean(solid)==1.;assert max(abs(delta))<20
    oasis=json.loads((ROOT/'work/grass_additions_r6/checks.json').read_text())['oasis']['mean_added_alpha_area_vs_ground']
    assert oasis>checks['thick']['mean_added_alpha_area_vs_ground']>checks['thin']['mean_added_alpha_area_vs_ground']>checks['earth']['mean_added_alpha_area_vs_ground']
    checks['density_gradient_verified']=True;(OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGBA',(1120,865),BG);d=ImageDraw.Draw(board);d.text((18,12),'Grass family — sharp blades with progressively more open spacing',font=font,fill='white')
    of=json.loads((ROOT/'work/grass_additions_r6/plan.json').read_text())['families']['oasis']
    for index,(name,label) in enumerate((('oasis','Approved Oasis — 6 clumps/tile'),('thick','Thick Scrub — 4 clumps/tile'),('thin','Thin Scrub — 3 clumps/tile'),('earth','Dry Earth — 2 clumps/tile'))):
        x=(index%2)*560;y=60+(index//2)*380;d.text((x+18,y),label,font=small,fill='white')
        f=of if name=='oasis' else plan['families'][name];folder=ROOT/'work/grass_additions_r6/frames/oasis' if name=='oasis' else OUT/f'frames/{name}'
        board.alpha_composite(field(f,folder),(x+8,y+28))
    d.text((18,830),'PROPOSED dry-grass variants — local grass palettes on 3D materials; flat ground; no installation.',font=small,fill='white')
    board.convert('RGB').save(OUT/'grass_density_gradient.png')
    comparison=Image.new('RGBA',(1120,1145),BG);cd=ImageDraw.Draw(comparison)
    cd.text((18,10),'Dry grasses — surface / new sharp grass layer',font=font,fill='white')
    for index,(name,label) in enumerate((('thick','Thick Scrub'),('thin','Thin Scrub'),('earth','Dry Earth'))):
        y=48+index*350;cd.text((18,y),label+' — base surface',font=small,fill='white');cd.text((578,y),label+' — grass added',font=small,fill='white')
        comparison.alpha_composite(field(plan['families'][name],base_only=True),(8,y+22));comparison.alpha_composite(field(plan['families'][name],OUT/f'frames/{name}'),(568,y+22))
    cd.text((18,1114),'PROPOSED — actual mesh blades; progressively sparse patch-wide scatter; source ground stays flat.',font=small,fill='white')
    comparison.convert('RGB').save(OUT/'dry_grass_before_after.png')
    dest=Path.home()/'Downloads/Byzantine Dry Grass Gradient R7';dest.mkdir(exist_ok=True)
    for filename in ('grass_density_gradient.png','dry_grass_before_after.png'):shutil.copy2(OUT/filename,dest/filename)
    print(json.dumps(checks,indent=2))
parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');parser.add_argument('--calibrate',action='store_true');args=parser.parse_args()
if args.prepare:prepare()
elif args.calibrate:calibrate()
else:finish()
