"""Audit installed art and preview a grassier default plus flat rocky singles.

Local deterministic composition only. No image deformation or installation.
Preserves original 3D grass renders and native anchors. Run with --game PATH.
"""
from pathlib import Path
import argparse, json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/terrain_resume_2026_10_05'
ORDER=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readrows(p):return [x.split('\t') for x in p.read_text().splitlines() if x and not x.startswith('#')]
def tile(im,pivot):
    out=Image.new('RGBA',(128,128))
    out.alpha_composite(im,(round(64-im.width*pivot[0]),round(80-im.height*(1-pivot[1]))))
    return out
def field(items,base,n=8,singles=False):
    out=Image.new('RGBA',(576,340),'#797467')
    for r,c in ORDER(n):
        off=(r*n+c)%36 if singles else 88+((r//4)*2+c//4)*16+ORDER(4).index((r%4,c%4))
        im,pivot=items[base+off]
        x=288+(c-r)*32;y=42+(c+r)*16
        out.alpha_composite(im,(round(x-im.width*pivot[0]),round(y-im.height*(1-pivot[1]))))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    game=a.game/'BepInEx/plugins/LandscapeThemes/themes/byzantine'
    receipt=json.loads((ROOT/'runtime/art-installed-2026-10-05.json').read_text())
    missing=[];different=[]
    for f in receipt['files']:
        path=game/f['path']
        if not path.is_file():missing.append(f['path'])
        elif sha(path)!=f['sha256']:different.append(f['path'])
    items={}
    table=readrows(game/'terrain/frames.tsv')
    for r in table:
        if r[0]=='55' and r[2]=='0':
            items[int(r[1])]=(Image.open(game/'terrain'/r[4]).convert('RGBA'),(float(r[7]),float(r[8])))
    for r in readrows(game/'frames.tsv'):
        sid=int(r[1])
        if sid not in items:items[sid]=(Image.open(game/r[2]).convert('RGBA'),(float(r[5]),float(r[6])))
    sources={};default={};flat={}
    soil_plan=json.loads((ROOT/'work/grass_gradient_r7/plan.json').read_text())['families']['earth']
    rows={r['id']:r for r in soil_plan['rows']}
    ref=ROOT/'tools/compose_grass_additions_r5.py'
    scope={'__file__':str(ref),'__name__':'grass_helpers'}
    exec(compile(ref.read_text().split("\nsource=ROOT/'tools/compose_grass_additions_r1.py'")[0],str(ref),'exec'),scope)
    for sid in range(393,457):
        off=sid-305
        thin_path=ROOT/f'work/landscape_tone_r7/terrain/{761+off:04d}.png'
        soil_path=ROOT/f'work/grass_gradient_r7/soil_native/{sid:04d}.png'
        soil=Image.open(soil_path).convert('RGBA');sp=rows[sid]['source_pivot']
        thin=Image.open(thin_path).convert('RGBA')
        # SH1 flat 4x4 Thin Scrub pieces have the standard 16.5px bottom anchor.
        tp=(.5,16.5/thin.height)
        tc=np.array(tile(thin,tp));ec=np.array(tile(soil,sp));both=(tc[:,:,3]>0)&(ec[:,:,3]>0)
        # Candidate surface shares 75% of the accepted dry grass surface, with
        # 25% of the old Earth texture retained where both ground planes exist.
        candidate=tc.copy();candidate[both,:3]=np.rint(.75*tc[both,:3]+.25*ec[both,:3]).astype(np.uint8)
        base=Image.fromarray(candidate)
        raw_path=ROOT/f'work/grass_gradient_r7/renders/earth/{sid}.png'
        layer=scope['resolve_blades'](Image.open(raw_path).convert('RGBA'),tuple(rows[sid]['size']))
        base.alpha_composite(tile(layer,rows[sid]['pivot']))
        dest=OUT/f'grassier_default/{sid:04d}.png';dest.parent.mkdir(exist_ok=True);base.save(dest)
        default[sid]=(base,(.5,48/128))
        assert base.width==128 and np.array_equal(np.array(layer)[:,:,3],np.array(scope['resolve_blades'](Image.open(raw_path).convert('RGBA'),tuple(rows[sid]['size'])))[:,:,3])
        for path in (thin_path,soil_path,raw_path):sources[str(path.relative_to(ROOT))]=sha(path)
    # Flat rocky patches replace mound-only variants with complete unchanged
    # flat-source diamonds. No scaling, flattening warp or height remapping.
    flat_donors=[sid for sid in range(697,761) if items[sid][0].size==(64,32)]
    assert len(flat_donors)>20
    for sid in range(609,645):
        donor=flat_donors[(sid-609)%len(flat_donors)]; im,pivot=items[donor]
        assert im.width==64 and im.height==32
        flat[sid]=(im.copy(),pivot)
        dest=OUT/f'flat_rocky/{sid:04d}.png';dest.parent.mkdir(exist_ok=True);im.save(dest)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGB',(1728,810),'#797467');d=ImageDraw.Draw(board)
    d.text((18,12),'Default ground - existing surface / grassier shared-surface candidate',font=title,fill='white')
    for k,(label,source,base) in enumerate((('Installed default Earth',items,305),('Proposed default - original 3D blades retained',default,305),('Accepted Thin Scrub - unchanged',items,761))):
        im=field(source,base);board.paste(im.convert('RGB'),(576*k,72));d.text((576*k+16,48),label,font=font,fill='white')
    for k,(label,source,base) in enumerate((('Installed Oasis - plants on 4x4 patches only',items,457),('Accepted Thick Scrub - unchanged',items,1193),('Rocky surface - unchanged flat macro patches',items,609))):
        im=field(source,base);board.paste(im.convert('RGB'),(576*k,449));d.text((576*k+16,425),label,font=font,fill='white')
    d.text((18,782),'PROPOSED, not installed. Same ground projection; no geometry warp. Oasis coverage needs all smaller frame variants.',font=font,fill='white')
    board.save(OUT/'terrain_family_comparison.png')
    rock=Image.new('RGB',(1152,416),'#797467');d=ImageDraw.Draw(rock)
    for k,(label,src) in enumerate((('Installed rocky singles - mound variants',items),('Proposed flat rocky singles',flat))):
        rock.paste(field(src,609,singles=True).convert('RGB'),(576*k,50));d.text((576*k+16,13),label,font=title,fill='white')
    d.text((18,390),'Unchanged flat rocky source pixels; native-size diamonds and pivots. Preview only.',font=font,fill='white')
    rock.save(OUT/'flat_rocky_comparison.png')
    audit={'state':'PROPOSED','installed_files_checked':len(receipt['files']),'missing':missing,'hash_mismatches':different,
           'oasis_palette_frames_installed':152,'oasis_plants_frames_installed':64,'oasis_missing_plant_frames':88,
           'oasis_plant_ids':[545,608],'ground_candidate_frames':64,'rocky_flat_candidate_frames':36,
           'other_grasses_changed':False,'ground_method':'75% accepted Thin Scrub surface +25% flat Earth soil; unchanged Earth 3D blade layer',
           'sources':sources,'installation':False}
    (OUT/'audit_and_recipe.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps({k:v for k,v in audit.items() if k!='sources'}))
if __name__=='__main__':main()
