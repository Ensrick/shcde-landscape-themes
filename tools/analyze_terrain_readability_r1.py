"""Offline stock/R2 native-scale texture diagnosis; reversible finish experiments."""
from pathlib import Path
import hashlib,json,os,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/terrain_readability_r1'
SRC=ROOT/'work/mediterranean_rocky_r2'
NATIVE=ROOT/'work/legacy_terrain/crusader'
OUT.mkdir(parents=True,exist_ok=True)
inventory=json.loads((NATIVE/'inventory.json').read_text())
inputs={}
def load(path):
    inputs[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    return Image.open(path).convert('RGBA')
font_dir=Path(os.environ.get('WINDIR','/'))/'Fonts'
def font(size,bold=False):
    p=font_dir/('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(p),size) if p.exists() else ImageFont.load_default(size=size)
def blur(a,sigma):
    radius=int(3*sigma+1)
    kernel=np.exp(-.5*(np.arange(-radius,radius+1)/sigma)**2)
    kernel/=kernel.sum()
    padded=np.pad(a,((radius,radius),(radius,radius)),mode='reflect')
    horizontal=sum(w*padded[:,i:i+a.shape[1]] for i,w in enumerate(kernel))
    return sum(w*horizontal[i:i+a.shape[0]] for i,w in enumerate(kernel))
def luma(rgb):
    return np.asarray(rgb,dtype=float) @ np.array([.2126,.7152,.0722])
def crop(a):
    # Inside the fully covered diamond, excluding native tile overhang/background.
    return a[96:192,176:368]
def metrics(rgb):
    y=luma(rgb)
    p=np.percentile(y,[5,10,50,90,95])
    h=np.histogram(y,bins=np.linspace(0,256,65))[0]
    return {'mean_luma':float(y.mean()),'luma_std':float(y.std()),
        'luma_percentiles_5_10_50_90_95':p.tolist(),'p90_minus_p10':float(p[3]-p[1]),
        'fine_rms_sigma_0_7':float(np.sqrt(np.mean((y-blur(y,.7))**2))),
        'medium_rms_sigma_0_7_to_2':float(np.sqrt(np.mean((blur(y,.7)-blur(y,2.))**2))),
        'broad_rms_sigma_2_to_5':float(np.sqrt(np.mean((blur(y,2.)-blur(y,5.))**2))),
        'mean_rgb':np.asarray(rgb,dtype=float).mean(axis=(0,1)).tolist(),
        'mean_hsv_saturation':float(np.mean((np.max(rgb,axis=2)-np.min(rgb,axis=2))/np.maximum(np.max(rgb,axis=2),1))),
        'adjacent_gradient_mean':float((np.abs(np.diff(y,axis=0)).mean()+np.abs(np.diff(y,axis=1)).mean())*.5),
        'luma_histogram_64_bins':h.tolist()}
def stock_field(base):
    canvas=Image.new('RGBA',(544,320),(0,0,0,0))
    order=sorted(((r,c) for r in range(4) for c in range(4)),key=lambda rc:(sum(rc),rc[0]))
    pieces=[]
    for pattern,(r0,c0) in enumerate(((0,0),(0,4),(4,0),(4,4))):
        for index,(r,c) in enumerate(order):
            pieces.append((r0+r,c0+c,base+88+pattern*16+index))
    for r,c,sid in sorted(pieces,key=lambda p:(p[0]+p[1],p[0])):
        im=load(NATIVE/'tile_land_macros'/f'{sid:04}.png')
        ref=inventory['sprites'][f'tile_land_macros/{sid}']
        assert im.width==64 and ref['ppu']==64
        x=round(272+(c-r)*32-im.width*ref['pivot'][0])
        y=round(42+(r+c)*16-im.height*(1-ref['pivot'][1]))
        canvas.alpha_composite(im,(x,y))
    a=np.array(canvas)
    # Extracted texture encoding has 251-254 alpha residuals; exclude real transparent edges.
    assert np.all(crop(a)[:,:,3]>=250),'Stock diagnostic includes transparent edge'
    return crop(a[:,:,:3])
def finish(rgb,fine_gain,local_gain):
    y=luma(rgb)
    # Native-pixel luminance finish after the one whole-field downsample.
    fine=y-blur(y,.65)
    detail=y-blur(y,3.)
    # Suppress tiny fine fluctuations instead of amplifying all sampling noise.
    weight=np.clip((np.abs(fine)-.8)/1.6,0,1)
    delta=fine_gain*fine*weight+local_gain*detail
    result=rgb.astype(float)+delta[:,:,None]
    clipping=float(np.mean(np.any((result<0)|(result>255),axis=2)))
    return np.clip(np.rint(result),0,255).astype(np.uint8),clipping

report={'state':'PROPOSED','kind':'diagnosis','installed':False,'source_art_changed':False,
    'method':'Offline native PNG reference; 64px tile scale, cropped 192x96 opaque centres; five different art families, not matching content.',
    'limits':'Runtime light/tint not simulated; sharpness statistics do not prove artistic quality; brighter colours affect gradients.',
    'families':{}}
board=Image.new('RGB',(1060,810),'#716956')
d=ImageDraw.Draw(board)
d.text((16,10),'Native terrain detail: stock / current / finishing experiment',font=font(24,True),fill='white')
d.text((16,43),'Actual native pixels; no smooth enlargement. No source art changed.',font=font(17),fill='white')
for col,title in enumerate(('Game terrain','Current R2','Native detail finish','Stronger finish')):
    d.text((16+260*col,76),title,font=font(18,True),fill='white')
curves=Image.new('RGB',(1060,560),'#f3efe4')
cd=ImageDraw.Draw(curves)
cd.text((16,10),'Texture signal across pixel scales - mean-brightness normalized',font=font(23,True),fill='#27251d')
cd.text((16,43),'Local RMS contrast: 0.7 / 0.7-2 / 2-5 pixel bands. Not a quality score.',font=font(17),fill='#27251d')
for row,(key,label,base) in enumerate((('earth','Earth',305),('rocky','Rocky',153),('scrub','Thin',761),('thick_scrub','Thick',1193),('oasis','Oasis',457))):
    stock=stock_field(base)
    current=np.array(load(SRC/f'{key}_native.png').convert('RGB'))
    # R2 is a fully covered rectangular field. Centre crop with same physical pixel scale.
    current=current[80:176,160:352]
    assert current.shape==stock.shape==(96,192,3)
    moderate,clip=finish(current,.65,.30)
    strong,clip_strong=finish(current,1.0,.60)
    a,b=metrics(stock),metrics(current)
    # Relative texture contrast, retaining colour offsets and without clipping for statistics.
    normalized=current.astype(float)*(a['mean_luma']/b['mean_luma'])
    aligned=metrics(normalized)
    family={'stock':a,'current':b,'mean_aligned_current':aligned,
        'moderate':metrics(moderate),'strong':metrics(strong),
        'moderate_clipped_fraction':clip,'strong_clipped_fraction':clip_strong}
    alpha=np.array(load(SRC/f'{key}_grass.png').resize((512,256),Image.Resampling.LANCZOS).getchannel('A'),dtype=float)/255.
    family['native_grass_alpha']={'mean':float(alpha.mean()),'solid_pixel_fraction_alpha_above_0_9':float(np.mean(alpha>.9)),
        'partly_covered_pixel_fraction_alpha_0_1_to_0_9':float(np.mean((alpha>.1)&(alpha<.9)))}
    report['families'][key]=family
    y=108+row*138
    for col,(name,rgb) in enumerate((('stock',stock),('current',current),('moderate',moderate),('strong',strong))):
        im=Image.fromarray(rgb)
        im.save(OUT/f'{key}_{name}.png')
        d.text((16+260*col,y),label,font=font(17),fill='white')
        # 192x96 pixels displayed directly; no smooth UI-style enlargement in file.
        board.paste(im,(16+260*col,y+24))
    # Graph three spatial-frequency bands; scale common per family.
    x0=24+(row%3)*348;y0=105+(row//3)*230
    vals=[[record[k] for k in ('fine_rms_sigma_0_7','medium_rms_sigma_0_7_to_2','broad_rms_sigma_2_to_5')]
          for record in (a,aligned,metrics(moderate.astype(float)*(a['mean_luma']/luma(moderate).mean())))]
    maximum=max(max(v) for v in vals)*1.2
    cd.text((x0,y0-26),label,font=font(18,True),fill='#27251d')
    cd.line((x0,y0,x0,y0+155,x0+284,y0+155),fill='#88836f',width=1)
    for step in range(4):
        py=y0+155-step*155/3
        cd.text((x0-20,py-7),f'{maximum*step/3:.0f}',font=font(12),fill='#686251')
    for data,color in zip(vals,('#7b5226','#477143','#365a99')):
        pts=[(x0+35+i*110,y0+155-v/maximum*155) for i,v in enumerate(data)]
        cd.line(pts,fill=color,width=3)
        for px,py in pts:cd.ellipse((px-3,py-3,px+3,py+3),fill=color)
    for i,band in enumerate(('Fine','Medium','Broad')):cd.text((x0+15+i*110,y0+161),band,font=font(13),fill='#27251d')
cd.text((735,389),'Brown: extracted game',font=font(16),fill='#7b5226')
cd.text((735,421),'Green: current R2',font=font(16),fill='#477143')
cd.text((735,453),'Blue: moderate finish',font=font(16),fill='#365a99')
board.save(OUT/'native_detail_comparison.png')
curves.save(OUT/'texture_frequency_curves.png')
report['finishing_experiments']={'moderate':{'fine_sigma':.65,'fine_gain':.65,'local_sigma':3.,'local_gain':.30},
    'strong':{'fine_sigma':.65,'fine_gain':1.,'local_sigma':3.,'local_gain':.60},
    'not_approved':True,'no_random_noise_added':True,'alpha_not_modified':True}
report['input_sha256']=inputs
report['input_sha256'][Path(__file__).relative_to(ROOT).as_posix()]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
(OUT/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
target=Path.home()/'Downloads/Byzantine Terrain Detail Diagnosis R1'
target.mkdir(parents=True,exist_ok=True)
for name in ('native_detail_comparison.png','texture_frequency_curves.png','analysis.json'):
    shutil.copy2(OUT/name,target/name)
print(json.dumps({key:{'stock_fine_rms':v['stock']['fine_rms_sigma_0_7'],
    'ours_aligned_fine_rms':v['mean_aligned_current']['fine_rms_sigma_0_7'],
    'stock_medium_rms':v['stock']['medium_rms_sigma_0_7_to_2'],
    'ours_aligned_medium_rms':v['mean_aligned_current']['medium_rms_sigma_0_7_to_2'],
    'stock_p90_p10':v['stock']['p90_minus_p10'],'ours_p90_p10':v['current']['p90_minus_p10'],
    'grass_alpha':v['native_grass_alpha'],'moderate_clipping':v['moderate_clipped_fraction']} for key,v in report['families'].items()},indent=2))
