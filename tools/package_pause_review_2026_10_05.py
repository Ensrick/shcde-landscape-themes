"""Build the author's pause checkpoint as an art-only patch for installed 0.2.6.

No game process or DLL changes. Originals and previous builds are preserved.
Usage: python tools/package_pause_review_2026_10_05.py --game GAME_FOLDER
"""
from pathlib import Path
import argparse, hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT.parent / 'byzantine-building-preview'
H = ART / 'hovels_nano_candidates_r1'
OUT = ROOT / 'work/pause_review_2026_10_05'
PATCH = OUT / 'patch'
SIZE = (320, 448)
STARTS = [765, 781, 797, 813, 1192, 1208, 1224]
IDS = ['A03', 'C02', 'C03', 'C07', 'F04', 'F22', 'F19']
POSITIONS = [(160 + (col-(count-1)/2)*64, 416.5-row*16)
             for row, count in enumerate([1,2,3,4,3,2,1]) for col in range(count)]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
def rows(p): return [s.split('\t') for s in p.read_text().splitlines() if s and not s.startswith('#')]

def main():
    args=argparse.ArgumentParser(); args.add_argument('--game', type=Path, required=True); a=args.parse_args()
    installed=a.game/'BepInEx/plugins/LandscapeThemes/themes/byzantine'
    OUT.mkdir(parents=True, exist_ok=True); PATCH.mkdir(parents=True, exist_ok=True)
    terrain=Image.open(H/'ground_backing_r1/opaque_dry_earth.png').convert('RGBA')
    mask=np.array(Image.open(H/'exact_footprints_r1/footprint_4x4_mask.png'))>0
    assert np.all(np.array(terrain)[mask,3]==255)
    meta={r['index']:r for r in json.loads((ART/'hovels_r1/native_survey/metadata.json').read_text()) if r['group']=='tile_buildings2'}
    provisional={r['id']:r for r in json.loads((H/'exact_footprints_r2/manifest.json').read_text())['records']}
    layers={'A03':'A03_placement_r6/A03_house_only.png', 'C02':'C02_rear_alignment_r10/C02_house_only.png',
            'C03':'C03_rear_alignment_r6/C03_house_only.png', 'C07':'C07_rear_alignment_r5/C07_house_only.png',
            'F04':'F04_rear_alignment_r5/F04_house_only.png'}
    table=['# Pause review art revision 2026-10-05; 112 hovel tiles; not author accepted']
    records=[]; checks=[]; files=[]
    board=Image.new('RGB',(1280,980),'#797467'); draw=ImageDraw.Draw(board)
    for variant,(label,start) in enumerate(zip(IDS,STARTS),1):
        if label in layers:
            path=H/layers[label]; house=Image.open(path).convert('RGBA')
            placement=layers[label]
        else:
            path=H/f'exact_footprints_r1/{label}_provisional_cutout.png'
            im=Image.open(path).convert('RGBA'); r=provisional[label]
            w=r['house_width']; house=Image.new('RGBA',SIZE)
            house.alpha_composite(im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS),tuple(r['house_position']))
            placement='Provisional R2 uniform original-art fit; not individually reviewed'
        target=terrain.copy(); target.alpha_composite(house); pixels=np.array(target)
        assert np.all(pixels[mask,3]==255)
        target.save(OUT/f'{label}_backed.png')
        owner=np.full((448,320),-1,dtype=np.int16)
        for j in reversed(range(16)):
            stock=meta[start+j]; native=Image.open(ART/f'hovels_r1/native_survey/tile_buildings2/{start+j:04d}.png').convert('RGBA')
            aa=np.array(native.getchannel('A')); sx,sy=POSITIONS[j]
            x=round(sx-native.width*stock['pivot'][0]); y=round(sy-native.height*(1-stock['pivot'][1]))
            x0=max(0,x);x1=min(320,x+native.width);y0=max(0,y);y1=min(448,y+native.height)
            owner[y0:y1,x0:x1][aa[y0-y:y1-y,x0-x:x1-x]>8]=j
        for x in range(320):
            eligible=[j for j,(sx,sy) in enumerate(POSITIONS) if sx-32<=x<sx+32]
            if eligible: owner[:,x][owner[:,x]<0]=min(eligible)
            else: owner[:,x][owner[:,x]<0]=min(range(16),key=lambda j:abs(POSITIONS[j][0]-x))
        assert np.all(owner[pixels[:,:,3]>0]>=0)
        rebuilt=Image.new('RGBA',SIZE)
        for j,(sx,sy) in enumerate(POSITIONS):
            yy,xx=np.where((owner==j)&(pixels[:,:,3]>0))
            x=int(sx-32);bottom=int(sy+16.5);top=int(yy.min()) if len(yy) else bottom-32
            if len(xx): x=min(x,int(xx.min()))
            if len(yy): bottom=max(bottom,int(yy.max())+1)
            tile_width=max(64,int(xx.max())-x+1) if len(xx) else 64
            part=pixels[top:bottom,x:x+tile_width].copy();part[:,:,3][owner[top:bottom,x:x+tile_width]!=j]=0
            im=Image.fromarray(part); rel=f'tile_buildings2/{start+j:04d}.png';dest=PATCH/'buildings'/rel
            dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest)
            table.append(f'7\t{start+j}\t0\t0\t{rel}\t{tile_width}\t{bottom-top}\t{(sx-x)/tile_width}\t{(bottom-sy)/(bottom-top)}\t64')
            rebuilt.alpha_composite(im,(x,top)); files.append({'path':rel,'sha256':sha(dest)})
        actual=np.array(rebuilt);visible=pixels[:,:,3]>0
        assert np.array_equal(actual[:,:,3],pixels[:,:,3]) and np.array_equal(actual[visible],pixels[visible])
        rebuilt.save(OUT/f'{label}_assembled.png')
        x=((variant-1)%4)*320;y=((variant-1)//4)*470
        board.paste(rebuilt,(x,y+25),rebuilt);draw.text((x+12,y+5),f'{variant}: {label}',fill='white')
        records.append({'variant':variant,'id':label,'first':start,'count':16,'source':str(path.relative_to(ROOT.parent)),
                        'source_sha256':sha(path),'placement':placement,'footprint':[4,4],
                        'approval':'C02/C03 preview approved; C07 approved conditional on backing, now fulfilled' if label in ('C02','C03','C07') else 'provisional'})
        checks.append({'id':label,'ground_missing_pixels':0,'visible_rgba_exact_reassembly':True})
    board.save(OUT/'installed_houses.png')
    tsv=PATCH/'buildings/frames.tsv'; tsv.write_text('\n'.join(table)+'\n',encoding='utf-8')
    files.insert(0,{'path':'frames.tsv','sha256':sha(tsv)})
    write(PATCH/'buildings/manifest.json',{'schema':'landscape_byzantine_hovels/1','entries':112,'variants':records,'files':files,
          'art_revision':'pause-review-2026-10-05','scope':'Local per-map private hovel replacements',
          'limitations':'A03 uses ungenerated original R6 placement; latest AI wall edit contains guides and is not calibrated. F22/F19 provisional. Native fire/construction/ruins retained.'})
    # Patch supplemental terrain, preserving every existing rock/slope/olive resource.
    table_map={(int(r[0]),int(r[1])):r for r in rows(installed/'terrain/frames.tsv')}
    supplemental=PATCH/'terrain';supplemental.mkdir(exist_ok=True)
    changed_terrain=[]
    def add_frame(sid,source,size,pivot):
        rel=f'tile_land_macros/{sid:04d}.png';dest=supplemental/rel;dest.parent.mkdir(exist_ok=True)
        im=Image.open(source);assert im.size==tuple(size)
        shutil.copy2(source,dest)
        table_map[(55,sid)]=['55',str(sid),'0','0',rel,str(size[0]),str(size[1]),str(pivot[0]),str(pivot[1]),'64']
        changed_terrain.append({'id':sid,'source':str(source.relative_to(ROOT)),'source_sha256':sha(source)})
    inv=json.loads((ROOT/'tools/tile_land_macros_specs.json').read_text())
    # All Oasis base frames use the warmer R3 surface; the 64 completed macro
    # blade frames are then substituted at their expanded, verified pivots.
    for sid in range(457,609):
        source=ROOT/f'work/oasis_harmony_r3/oasis/{sid:04d}.png'
        spec=table_map[(55,sid)];add_frame(sid,source,(int(spec[5]),int(spec[6])),(float(spec[7]),float(spec[8])))
    for round_name in ('grass_additions_r6','grass_gradient_r7'):
        plan=json.loads((ROOT/f'work/{round_name}/plan.json').read_text())
        for name,family in plan['families'].items():
            for r in family['rows']:
                add_frame(r['id'],ROOT/f"work/{round_name}/frames/{name}/{r['id']:04d}.png",r['size'],r['pivot'])
                assert abs(r['pivot'][0]*r['size'][0]-32-r['source_pivot'][0]*r['source_size'][0])<1e-6
                assert abs(r['pivot'][1]*r['size'][1]-16-r['source_pivot'][1]*r['source_size'][1])<1e-6
    (supplemental/'frames.tsv').write_text('# Pause review; complete existing mappings plus 64 Earth macro overrides\n'+'\n'.join('\t'.join(table_map[k]) for k in sorted(table_map))+'\n',encoding='utf-8')
    # Preserve 0.2.6 main terrain, with all 152 approved short/sparse Earth
    # frames; supplemental macro mappings override 64 with the latest blades.
    main_rows=rows(installed/'frames.tsv')
    for row in main_rows:
        sid=int(row[1])
        if 305<=sid<=456:
            source=ROOT/f'work/custom_grass_sparse_r7/tile_land_macros/{sid}.png';im=Image.open(source)
            dest=PATCH/row[2];dest.parent.mkdir(exist_ok=True);shutil.copy2(source,dest)
            assert im.width==int(row[3]);row[4]=str(im.height)
    (PATCH/'frames.tsv').write_text('# theme=byzantine art=real revision=pause-review-2026-10-05\n'+'\n'.join('\t'.join(r) for r in main_rows)+'\n',encoding='utf-8')
    old=json.loads((installed/'terrain/manifest.json').read_text());old['entries']=len(table_map)
    old['art_revision']='pause-review-2026-10-05';old['completed_grass_macros']=256
    paths={f['path']:f for f in old['files']}
    for p in supplemental.rglob('*'):
        if p.is_file():paths[p.relative_to(supplemental).as_posix()]={'path':p.relative_to(supplemental).as_posix(),'sha256':sha(p)}
    old['files']=list(paths.values());write(supplemental/'manifest.json',old)
    write(OUT/'checks.json',{'pass':True,'houses':checks,'house_frames':112,'supplemental_entries':len(table_map),
          'new_grass_macro_frames':256,'terrain_inputs':changed_terrain,'no_dll_changes':True,
          'trees':'Existing forest_r7 unchanged; approved dimmer lighting not fully rendered.',
          'walls':'Preview only, no native castle routing exists in installed runtime.',
          'transitions':'New vegetation only on complete 4x4 macro variants; remaining sizes and mixed joins pending.'})
    manifest={'revision':'pause-review-2026-10-05','base_plugin_version':'0.2.6','files':[
        {'path':p.relative_to(PATCH).as_posix(),'sha256':sha(p)} for p in sorted(PATCH.rglob('*')) if p.is_file()]}
    write(OUT/'patch_manifest.json',manifest)
    print(json.dumps({'patch':str(PATCH),'files':len(manifest['files']),'house_frames':112,'grass_macros':256,'checks':'PASS'}))

if __name__=='__main__': main()
