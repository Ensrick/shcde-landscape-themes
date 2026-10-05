"""Prepare model palettes/calibration and compare sparse additions to native grass."""
from pathlib import Path
import argparse,json,hashlib,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_additions_r1'
Y=np.array([.2126,.7152,.0722]);BG=(72,76,62,255)
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def linear(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');parser.add_argument('--calibrate',action='store_true');args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.prepare:
        meta=json.loads((ROOT/'work/legacy_terrain/stronghold/inventory.json').read_text())['sprites'];families={}
        for name,base,source_base,folder in (('oasis',457,305,'work/oasis_harmony_r2/oasis'),('thin',761,761,'work/landscape_tone_r7/terrain'),('thick',1193,609,'work/landscape_tone_r7/terrain')):
            rows=[];pixels=[]
            for off in range(88,152):
                sid=base+off;path=ROOT/folder/f'{sid:04d}.png';a=np.array(Image.open(path).convert('RGBA'))
                solid=a[a[:,:,3]>250,:3].astype(float);pixels.append(solid)
                rows.append({'id':sid,'offset':off,'source':str(path.relative_to(ROOT)),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                    'size':list(a.shape[1::-1]),'pivot':meta[f'tile_land_macros/{source_base+off}']['pivot']})
            rgb=np.concatenate(pixels);lum=rgb@Y;palette=[]
            for q in (.10,.50,.90,.97):
                lo,hi=np.quantile(lum,[max(0,q-.03),min(1,q+.03)])
                palette.append(np.median(rgb[(lum>=lo)&(lum<=hi)],axis=0).tolist())
            families[name]={'base':base,'rows':rows,'palette_srgb':palette,'target_mean_srgb':rgb.mean(axis=0).tolist()}
        (OUT/'plan.json').write_text(json.dumps({'state':'PROPOSED','families':families},indent=2),encoding='utf-8')
        print('GRASS_ADDITIONS_PREPARED');return
    plan=json.loads((OUT/'plan.json').read_text())
    if args.calibrate:
        gains={}
        for name,family in plan['families'].items():
            a=np.array(Image.open(OUT/f'calibration/{name}.png').convert('RGBA'));rgb=a[a[:,:,3]>160,:3]/255.
            assert len(rgb)>20,'Grass did not render'
            actual=linear(rgb).mean(axis=0);desired=linear(np.array(family['target_mean_srgb'])/255.)
            gain=np.clip(desired/actual,.25,4.)
            gains[name]={'linear_material_gain':gain.tolist(),'render_mean_srgb':(rgb.mean(axis=0)*255).tolist(),'target_mean_srgb':family['target_mean_srgb']}
            cover=np.array(Image.open(OUT/f'calibration/groundcover_{name}.png').convert('RGBA'))
            # Fine masked leaves are translucent at this pixel scale. Calibrate
            # their contribution with alpha weights rather than assuming that
            # each leaf supplies a fully opaque pixel.
            mask=cover[:,:,3]>40;cover_rgb=cover[mask,:3]/255.;assert len(cover_rgb)>20,'Groundcover did not render'
            actual_cover=np.average(linear(cover_rgb),axis=0,weights=cover[mask,3]/255.)
            cover_gain=np.clip(desired/actual_cover,.25,4.)
            gains[name]['groundcover_linear_gain']=cover_gain.tolist()
        (OUT/'calibration.json').write_text(json.dumps(gains,indent=2),encoding='utf-8');print(json.dumps(gains,indent=2));return
    recipe=json.loads((OUT/'render_recipe.json').read_text());assert recipe['complete']
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in recipe['source_hashes'].items()),'Render inputs changed'
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGBA',(1120,1135),BG);d=ImageDraw.Draw(board)
    d.text((18,12),'Native grass + sparse 3D clumps and flat leafy groundcover',font=font,fill='white')
    checks={}
    for row,(name,family) in enumerate(plan['families'].items()):
        base=family['base'];lookup={r['id']:r for r in family['rows']};field_before=Image.new('RGBA',(544,320),BG);field_after=field_before.copy()
        added=[];colours=[]
        for sid,r in lookup.items():
            src=ROOT/r['source'];assert hashlib.sha256(src.read_bytes()).hexdigest()==r['source_sha256']
            im=Image.open(src).convert('RGBA');raw=Image.open(OUT/f'renders/{name}/{sid}.png').convert('RGBA')
            # PIL resamples RGBA using associated alpha. Native pixels never resize.
            layer=raw.resize(im.size,Image.Resampling.LANCZOS);a=np.array(layer);native=np.array(im)
            a[:,:,3]=np.minimum(a[:,:,3],native[:,:,3]);layer=Image.fromarray(a)
            merged=Image.alpha_composite(im,layer);merged.putalpha(im.getchannel('A'))
            assert merged.size==im.size and merged.getchannel('A').tobytes()==im.getchannel('A').tobytes()
            dest=OUT/f'frames/{name}/{sid:04d}.png';dest.parent.mkdir(parents=True,exist_ok=True);merged.save(dest)
            added.append(float(a[:,:,3].sum()/255/(native[:,:,3]>250).sum()))
            colours.append(a[a[:,:,3]>150,:3])
        for rr,cc in order(8):
            off=88+((rr//4)*2+cc//4)*16+order(4).index((rr%4,cc%4));sid=base+off;r=lookup[sid]
            im=Image.open(ROOT/r['source']).convert('RGBA');new=Image.open(OUT/f'frames/{name}/{sid:04d}.png').convert('RGBA');px,py=r['pivot']
            xy=(round(272+(cc-rr)*32-im.width*px),round(42+(rr+cc)*16-im.height*(1-py)))
            field_before.alpha_composite(im,xy);field_after.alpha_composite(new,xy)
        y=67+row*345
        d.text((18,y-24),name.title()+' — original base',font=small,fill='white')
        d.text((578,y-24),name.title()+' — sparse model additions',font=small,fill='white')
        board.alpha_composite(field_before,(8,y));board.alpha_composite(field_after,(568,y))
        rgb=np.concatenate(colours).astype(float)
        checks[name]={'frames':64,'alpha_identical':True,'mean_added_coverage':float(np.mean(added)),
            'added_grass_mean_rgb':rgb.mean(axis=0).tolist(),'base_mean_rgb':family['target_mean_srgb']}
        assert .005<checks[name]['mean_added_coverage']<.09,'Addition is missing or too crowded'
        delta=rgb.mean(axis=0)-np.array(family['target_mean_srgb'])
        checks[name]['mean_rgb_delta']=delta.tolist()
        assert max(abs(delta))<10,'Added vegetation colour clashes with its base'
    d.text((18,1101),'PROPOSED — 4 irregular clumps + 1 small leaf patch per tile; flat base retained; not installed.',font=small,fill='white')
    board.convert('RGB').save(OUT/'grass_additions_comparison.png')
    proof=Image.new('RGBA',(900,755),BG);pd=ImageDraw.Draw(proof)
    pd.text((18,10),'Detail — native base / combined / added vegetation only',font=font,fill='white')
    for row,(name,family) in enumerate(plan['families'].items()):
        r=family['rows'][16];sid=r['id'];y=65+row*220
        pd.text((18,y-23),name.title(),font=small,fill='white')
        base=Image.open(ROOT/r['source']).convert('RGBA')
        combined=Image.open(OUT/f'frames/{name}/{sid:04d}.png').convert('RGBA')
        layer=Image.open(OUT/f'renders/{name}/{sid}.png').convert('RGBA')
        for col,im in enumerate((base.resize((base.width*4,base.height*4),Image.Resampling.NEAREST),combined.resize((base.width*4,base.height*4),Image.Resampling.NEAREST),layer)):
            proof.alpha_composite(im,(18+col*295,y))
    pd.text((18,725),'First two columns: enlarged native pixels. Last: original 4× Blender render.',font=small,fill='white')
    proof.convert('RGB').save(OUT/'grass_additions_detail.png')
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    dest=Path.home()/'Downloads/Byzantine Grass Additions R1';dest.mkdir(exist_ok=True)
    shutil.copy2(OUT/'grass_additions_comparison.png',dest/'grass_additions_comparison.png')
    shutil.copy2(OUT/'grass_additions_detail.png',dest/'grass_additions_detail.png')
    print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
