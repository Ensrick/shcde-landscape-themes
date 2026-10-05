"""Larger Oasis vegetation review with unchanged ground anchor and full tips."""
from pathlib import Path
import json,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_additions_r3';PAD=16
def padded_base(row):
    im=Image.open(ROOT/row['source']).convert('RGBA')
    out=Image.new('RGBA',(im.width,im.height+PAD),(0,0,0,0));out.alpha_composite(im,(0,PAD));return out
source=ROOT/'tools/compose_grass_additions_r1.py'
code=source.read_text(encoding='utf-8').rsplit("if __name__=='__main__':main()",1)[0]
for old,new in (
    ('work/grass_additions_r1','work/grass_additions_r3'),
    ('work/oasis_harmony_r2','work/oasis_harmony_r3'),
    ('Byzantine Grass Additions R1','Byzantine Grass Additions R3'),
    ("im=Image.open(src).convert('RGBA');raw=", "im=padded_base(r);raw="),
    ("a[:,:,3]=np.minimum(a[:,:,3],native[:,:,3]);layer=Image.fromarray(a)","layer=Image.fromarray(a)"),
    ("merged=Image.alpha_composite(im,layer);merged.putalpha(im.getchannel('A'))","merged=Image.alpha_composite(im,layer)"),
    ("assert merged.size==im.size and merged.getchannel('A').tobytes()==im.getchannel('A').tobytes()",
     "assert merged.size==im.size and np.all(np.array(merged)[:,:,3]>=native[:,:,3])"),
    ("im=Image.open(ROOT/r['source']).convert('RGBA');new=", "im=padded_base(r);new="),
    ("base=Image.open(ROOT/r['source']).convert('RGBA')", "base=padded_base(r)"),
    ("'alpha_identical':True", "'base_alpha_retained':True"),
    ("assert .005<checks[name]['mean_added_coverage']<.09", "assert .075<checks[name]['mean_added_coverage']<.28"),
    ('4 irregular clumps + 1 small leaf patch per tile; flat base retained', '8 larger clumps + wider leaf patch; full blade tips; fixed ground anchor'),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
if '--prepare' in sys.argv:
    main();path=OUT/'plan.json';plan=json.loads(path.read_text());plan['families']={'oasis':plan['families']['oasis']}
    for row in plan['families']['oasis']['rows']:
        row['source_size']=list(row['size']);row['source_pivot']=list(row['pivot'])
        row['size'][1]+=PAD;row['pivot'][1]=row['source_pivot'][1]*row['source_size'][1]/row['size'][1]
        assert abs(row['pivot'][1]*row['size'][1]-row['source_pivot'][1]*row['source_size'][1])<1e-9
    path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
elif '--calibrate' in sys.argv:main()
else:
    main()
    plan=json.loads((OUT/'plan.json').read_text());family=plan['families']['oasis'];lookup={r['id']:r for r in family['rows']}
    checks=json.loads((OUT/'checks.json').read_text());previous=json.loads((ROOT/'work/grass_additions_r2/checks.json').read_text())
    checks['oasis']['coverage_ratio_vs_r2']=checks['oasis']['mean_added_coverage']/previous['oasis']['mean_added_coverage']
    assert checks['oasis']['coverage_ratio_vs_r2']>2.5,'Change is still too subtle'
    changed=[];tip_pixels=[]
    for row in family['rows']:
        native=np.array(padded_base(row));combined=np.array(Image.open(OUT/f"frames/oasis/{row['id']:04d}.png").convert('RGBA'))
        raw=np.array(Image.open(OUT/f"renders/oasis/{row['id']}.png").convert('RGBA').resize(tuple(row['size']),Image.Resampling.LANCZOS))
        mask=raw[:,:,3]==0;assert np.array_equal(native[mask],combined[mask]),'Untouched base pixels changed'
        assert abs(row['pivot'][1]*row['size'][1]-row['source_pivot'][1]*row['source_size'][1])<1e-9
        changed.append(float(((np.abs(combined[:,:,:3].astype(float)-native[:,:,:3])>8).any(axis=2)&(native[:,:,3]>250)).sum()/(native[:,:,3]>250).sum()))
        tip_pixels.append(int(((native[:,:,3]==0)&(combined[:,:,3]>20)).sum()))
    checks['oasis'].update(mean_visibly_changed_base_fraction=float(np.mean(changed)),mean_new_silhouette_pixels=float(np.mean(tip_pixels)),top_padding_pixels=PAD,ground_anchor_identical=True)
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGBA',(1120,755),BG);d=ImageDraw.Draw(board)
    d.text((18,10),'Oasis — taller, wider grass clumps, twice as many',font=font,fill='white')
    for col,label in enumerate(('Previous — 4 smaller clumps','Proposed — 8 bigger clumps, full blade tips')):
        field=Image.new('RGBA',(544,340),BG)
        for r,c in order(8):
            off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sid=457+off;meta=lookup[sid]
            if col==0:
                path=ROOT/f'work/grass_additions_r2/frames/oasis/{sid:04d}.png';px,py=meta['source_pivot']
            else:path=OUT/f'frames/oasis/{sid:04d}.png';px,py=meta['pivot']
            im=Image.open(path).convert('RGBA');xy=(round(272+(c-r)*32-im.width*px),round(60+(r+c)*16-im.height*(1-py)))
            field.alpha_composite(im,xy)
        d.text((col*560+18,43),label,font=small,fill='white');board.alpha_composite(field,(col*560+8,70))
    row=family['rows'][16];sid=row['id']
    samples=((ROOT/f'work/grass_additions_r2/frames/oasis/{sid:04d}.png','Previous — enlarged native pixels'),(OUT/f'frames/oasis/{sid:04d}.png','Proposed — enlarged native pixels'),(OUT/f'renders/oasis/{sid}.png','Added layer — original 4× render'))
    for col,(path,label) in enumerate(samples):
        im=Image.open(path).convert('RGBA')
        if col<2:im=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
        d.text((col*373+18,443),label,font=small,fill='white');board.alpha_composite(im,(col*373+58,684-im.height))
    d.text((18,721),'PROPOSED — warmer colour preserved; ground stays flat and in place; blades can extend above it; not installed.',font=small,fill='white')
    board.convert('RGB').save(OUT/'larger_vegetation_comparison.png')
    dest=Path.home()/'Downloads/Byzantine Grass Additions R3';dest.mkdir(exist_ok=True)
    shutil.copy2(OUT/'larger_vegetation_comparison.png',dest/'larger_vegetation_comparison.png')
    print(json.dumps(checks,indent=2))
