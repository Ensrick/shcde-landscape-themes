"""Reference real land singles/edge variants, water banks and SH1 counterparts."""
from pathlib import Path
import hashlib
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw
from preview_native_ground_reference_r1 import ROOT, SOURCE, font, ENTRIES, verify_table

OUT = ROOT / 'work/ground_variants_r1'
OTHER = ROOT / 'work/legacy_terrain/stronghold'
WATER = ROOT.parent / 'crusader-de-moats/_extracted'
BG = '#716956'
INVENTORIES = {key: json.loads((path/'inventory.json').read_text()) for key, path in (('crusader',SOURCE),('stronghold',OTHER))}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def native(game, group, sid, report):
    directory = SOURCE if game == 'crusader' else OTHER
    path = directory/group/f'{sid:04}.png'
    im = Image.open(path).convert('RGBA')
    record = INVENTORIES[game]['sprites'][f'{group}/{sid}']
    assert im.size == tuple(record['image_size'])
    assert hashlib.sha256(im.tobytes()).hexdigest() == record['rgba_sha256']
    report['input_sha256'][path.relative_to(ROOT).as_posix()] = sha(path)
    return im, record


def paste_at_anchor(canvas, im, ref, x, y, scale=2):
    image = im.resize((im.width*scale, im.height*scale), Image.Resampling.NEAREST)
    pivot = ref['pivot']
    px, py = (pivot['x'],pivot['y']) if isinstance(pivot,dict) else pivot
    canvas.alpha_composite(image, (round(x-image.width*px), round(y-image.height*(1-py))))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    report = {'state':'PROPOSED','reference_only':True,'installed':False,
        'display_scale':2,'source_pixels_unmodified':True,'runtime_light_not_simulated':True,
        'input_sha256': {'tools/preview_ground_variants_r1.py':sha(Path(__file__)),
                         'tools/preview_native_ground_reference_r1.py':sha(ROOT/'tools/preview_native_ground_reference_r1.py')},
        'macro_table':verify_table(), 'ground_samples':{},'bank_samples':{},'sh1_comparison':{}}
    offsets=[0,16,20,24,28,88]
    headings=['Single','Darker single','Edge set A','Edge set B','Interior set','Macro piece']
    board=Image.new('RGBA',(1120,1320),BG); d=ImageDraw.Draw(board)
    d.text((16,10),'Ground pieces beyond the central patches',font=font(26,True),fill='white')
    d.text((16,48),'Original game pixels at2x. Edge-set pieces are not proof of cross-material transitions.',font=font(17),fill='white')
    for col,heading in enumerate(headings):
        d.text((190+col*152,87),heading,font=font(16,True),fill='white')
    for row,(key,label,base,description) in enumerate(ENTRIES[:-1]):
        y=126+row*145
        d.text((16,y+35),label.split('. ',1)[1],font=font(19,True),fill='white')
        ids=[]
        for col,offset in enumerate(offsets):
            sid=base+offset; im,ref=native('crusader','tile_land_macros',sid,report)
            paste_at_anchor(board,im,ref,254+col*152,y+99)
            d.text((190+col*152,y+116),str(sid),font=font(14),fill='#ede5cc')
            ids.append(sid)
        report['ground_samples'][key]={'ids':ids,'offsets':offsets,'group':'tile_land_macros'}
    board.convert('RGB').save(OUT/'ground_other_variants.png')

    # All36 Marsh singles: shades + edge/interior sets, preserving base anchors.
    marsh=Image.new('RGBA',(1160,720),BG);md=ImageDraw.Draw(marsh)
    md.text((16,10),'Marsh: all single, shade and edge/interior pieces',font=font(25,True),fill='white')
    md.text((16,46),'Actual frames1-36. Inspect the grassy-looking variants separately from water banks below.',font=font(17),fill='white')
    for i in range(36):
        sid=i+1; im,ref=native('crusader','tile_land_macros',sid,report)
        x,y=80+(i%8)*144,105+(i//8)*120
        paste_at_anchor(marsh,im,ref,x,y+80)
        md.text((x-54,y+96),str(sid),font=font(14),fill='#ede5cc')
    marsh.convert('RGB').save(OUT/'marsh_other_pieces.png')

    bank_records={group:{int(row['name'].rsplit(' ',1)[1]):row for row in json.loads((WATER/'sprites'/f'{group}.json').read_text())}
                  for group in ('tile_sea8','tile_sea_shore')}
    banks=Image.new('RGBA',(1120,970),BG);bd=ImageDraw.Draw(banks)
    bd.text((16,10),'Actual shoreline and water-bank pieces',font=font(26,True),fill='white')
    bd.text((16,48),'Native art at2x. Marsh-specific routing is not established by these isolated samples.',font=font(17),fill='white')
    sets=[('tile_sea8',[237,238,239,240,269,270],'Green-water banks: corners and one-sided edges'),
          ('tile_sea8',[271,272,301,302,303,304],'Green-water banks: more bank directions'),
          ('tile_sea8',[565,566,597,598,629,630],'Teal-water banks: dug-earth / rocky alternatives'),
          ('tile_sea_shore',[1,2,3,4,25,26],'Sea-shore transitions: real mixed shore/water artwork')]
    for row,(group,ids,label) in enumerate(sets):
        y=93+row*208
        bd.text((16,y),label,font=font(20,True),fill='white')
        for col,sid in enumerate(ids):
            path=WATER/'crops'/group/f'{group}_{sid:03}.png'
            im=Image.open(path).convert('RGBA'); ref=bank_records[group][sid]
            assert im.size==(int(ref['rect']['w']),int(ref['rect']['h']))
            paste_at_anchor(banks,im,ref,84+col*176,y+143)
            bd.text((22+col*176,y+165),f'{group} {sid}',font=font(13),fill='#ede5cc')
            report['input_sha256'][path.relative_to(ROOT.parent).as_posix()]=sha(path)
        report['bank_samples'][str(row)]={'group':group,'ids':ids,'exact_marsh_role_unverified':True}
    banks.convert('RGB').save(OUT/'actual_bank_edges.png')

    comparison=Image.new('RGBA',(1120,720),BG);cd=ImageDraw.Draw(comparison)
    cd.text((16,10),'Original Crusader DE / Stronghold1 DE counterparts',font=font(25,True),fill='white')
    cd.text((16,48),'Same native IDs compared; this does not prove alternate art is retained inside Crusader.',font=font(17),fill='white')
    for row,(key,base,total,ids) in enumerate([('Beach',913,152,[913,933,941,1001]),('Oil / Pitch',1065,128,[1065,1097,1129,1161]),('Marsh',1,152,[1,21,29,89])]):
        y=98+row*198
        cd.text((16,y),key,font=font(22,True),fill='white')
        diffs=[]; exact=0
        for sid in range(base,base+total):
            a,_=native('crusader','tile_land_macros',sid,report)
            b,_=native('stronghold','tile_land_macros',sid,report)
            aa,bb=np.array(a),np.array(b)
            if aa.shape==bb.shape:
                mask=(aa[:,:,3]>200)&(bb[:,:,3]>200)
                diffs.append(float(np.abs(aa[:,:,:3].astype(float)-bb[:,:,:3])[mask].mean()))
                exact+=int(np.array_equal(aa,bb))
        for col,game in enumerate(('crusader','stronghold')):
            x=16+col*552
            cd.text((x,y+34),'Crusader DE' if col==0 else 'Stronghold1 DE',font=font(17,True),fill='white')
            for j,sid in enumerate(ids):
                im,ref=native(game,'tile_land_macros',sid,report)
                paste_at_anchor(comparison,im,ref,x+64+j*132,y+154)
                cd.text((x+12+j*132,y+174),str(sid),font=font(13),fill='#ede5cc')
        report['sh1_comparison'][key]={'frames':total,'matching_dimensions':len(diffs),'exact_RGBA_matches':exact,
            'mean_opaque_rgb_difference':float(np.mean(diffs)),'alternate_retained_in_crusader_not_proven':True}
    comparison.convert('RGB').save(OUT/'sh1_beach_pitch_marsh.png')
    report['output_sha256']={p.name:sha(p) for p in OUT.glob('*.png')}
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    target=Path.home()/'Downloads/Crusader DE Ground Edges and Variants'
    target.mkdir(parents=True,exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():shutil.copy2(path,target/path.name)
    print(json.dumps(report['sh1_comparison'],indent=2))


if __name__=='__main__':main()
