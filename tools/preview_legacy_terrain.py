"""Compare existing Byzantine ground with retained native terrain, without deploying it.

Requires research_legacy_terrain.py for both installed games. No native pixels are
committed; outputs stay in work/legacy_terrain. These are offline texture previews,
not screenshots: in-game terrain lighting and height side faces are not simulated.
"""
from pathlib import Path
import hashlib
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'work/legacy_terrain'
BG = (42, 45, 43, 255)
C = json.loads((OUT/'crusader/inventory.json').read_text())
S = json.loads((OUT/'stronghold/inventory.json').read_text())
CURRENT = ROOT/'build/themes/byzantine/tile_land_macros'
TITLE = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 26)
LABEL = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 21)
SMALL = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)

def record(sid, game=C, group='tile_land_macros'):
    return game['sprites'][f'{group}/{sid}']

def native(sid, game='crusader', group='tile_land_macros'):
    return Image.open(OUT/game/group/f'{sid:04}.png').convert('RGBA')

def order(n):
    return sorted(((r,c) for r in range(n) for c in range(n)), key=lambda rc:(sum(rc),rc[0]))

def verify_layout():
    """Verify the row-major macro table for one native orientation against our layout.

    Addresses are version-specific. Fail rather than silently generate a false field.
    Native use of the four rotation tables was documented by prior Ghidra research.
    """
    dll = Path(C['source']).parent/'Plugins/x86_64/CrusaderDE.dll'
    blob = dll.read_bytes()
    pe = struct.unpack_from('<I', blob, 0x3c)[0]
    count = struct.unpack_from('<H', blob, pe+6)[0]
    header = pe+24+struct.unpack_from('<H', blob, pe+20)[0]
    def values(rva):
        for i in range(count):
            vs, va, size, raw = struct.unpack_from('<4I',blob,header+40*i+8)
            if va <= rva < va+vs:
                return list(struct.unpack_from('<64I',blob,raw+rva-va))
        raise ValueError(f'Native table not found: {rva:x}')
    tables = {}
    for n,rva in ((2,0x2d4900),(3,0x2d4a00),(4,0x2d4b00)):
        v = values(rva)
        seq = order(n)
        expected = [seq.index((r,c)) for r in range(n) for c in range(n)]
        assert v[32:32+n*n] == expected, (n,v,expected)
        tables[str(n)] = {'rva':hex(rva),'orientation_index':2,'row_major_piece_indices':expected}
    return {'dll_sha256':hashlib.sha256(blob).hexdigest(),'tables':tables}

def field(base, current=False):
    # Four complete 4x4 native macro patterns in an 8x8 field.
    ids = {}
    for pat,(r0,c0) in enumerate(((0,0),(0,4),(4,0),(4,4))):
        for k,(r,c) in enumerate(order(4)):
            ids[r0+r,c0+c] = base+88+pat*16+k
    out = Image.new('RGBA',(544,320),BG)
    for (r,c),sid in sorted(ids.items(),key=lambda kv:(sum(kv[0]),kv[0][0])):
        im = Image.open(CURRENT/f'{sid}.png').convert('RGBA') if current else native(sid)
        ref = record(sid)
        # Use the real bottom-origin Unity pivot, preserving grass overhangs.
        ax,ay = 272+(c-r)*32,42+(r+c)*16
        x = round(ax-im.width*ref['pivot'][0])
        y = round(ay-im.height*(1-ref['pivot'][1]))
        out.alpha_composite(im,(x,y))
    return out.resize((816,480),Image.Resampling.NEAREST)

def samples(base):
    out = Image.new('RGBA',(816,126),BG)
    d = ImageDraw.Draw(out)
    for col,offset in enumerate((0,4,16,28,36,52)):
        sid=base+offset
        im=native(sid); im=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
        x=col*136
        out.alpha_composite(im,(x,4))
        d.text((x+6,103),f'Frame {sid}',font=SMALL,fill=(188,191,185))
    return out

def compare_games(base):
    rgb,alpha=[],[]
    hashes_same=0
    for sid in range(base,base+152):
        a=np.asarray(native(sid),dtype=np.float32)
        b=np.asarray(native(sid,'stronghold'),dtype=np.float32)
        assert a.shape==b.shape
        mask=(a[:,:,3]>200)&(b[:,:,3]>200)
        rgb.append(float(np.abs(a[:,:,:3]-b[:,:,:3])[mask].mean()))
        alpha.append(float(np.abs(a[:,:,3]-b[:,:,3]).mean()))
        hashes_same+=record(sid)['rgba_sha256']==record(sid,S)['rgba_sha256']
    return {'frames':152,'equal_dimensions':152,'exact_rgba_matches':hashes_same,
        'opaque_rgb_mean_absolute_difference_0_255':float(np.mean(rgb)),
        'worst_frame_opaque_rgb_mean_difference':max(rgb),
        'alpha_mean_absolute_difference_0_255':float(np.mean(alpha)),
        'interpretation':'Visually matching art and frame layout; not byte-identical. Small pixel differences are consistent with different texture encoding, not proof of the encoding cause.'}

def compatibility(target,source):
    rows=[]
    for k in range(152):
        a,b=record(target+k),record(source+k)
        anchor_a=[a['size'][i]*a['pivot'][i] for i in (0,1)]
        anchor_b=[b['size'][i]*b['pivot'][i] for i in (0,1)]
        assert a['size'][0]==b['size'][0]==64
        assert a['ppu']==b['ppu']==64
        assert max(abs(x-y) for x,y in zip(anchor_a,anchor_b))<.001
        rows.append({'target':target+k,'source':source+k,'same_size':a['size']==b['size']})
    return {'mapping':rows,'all_152_width_ppu_anchor_match':True,
        'same_rect_size_count':sum(r['same_size'] for r in rows),
        'strategy':'Reference native source sprites with their own rect/pivot. Do not resize tall grass to target sprite height.'}

def main():
    report={'preview_only':True,'macro_layout':verify_layout(),
        'provenance':{str(s):compare_games(s) for s in (1345,1497)},
        'candidate_replacements':{'earth_to_dry_grass':compatibility(305,1345),
                                  'driven_sand_to_rough_earth':compatibility(609,1497)},
        'lighting':'Unchanged extracted pixels; runtime tile light not simulated.',
        'height_behavior':'Frame replacement alone does not enable SH1 automatic height-based terrain types.'}
    (OUT/'findings.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    canvas=Image.new('RGBA',(1700,1210),BG);d=ImageDraw.Draw(canvas)
    d.text((28,16),'Byzantine terrain | current ground and retained native alternatives',font=TITLE,fill='white')
    entries=((28,86,'Current Byzantine dry grass',305,True),
             (864,86,'Retained dry grass (already in Crusader DE)',1345,False),
             (28,636,'Current driven sand',609,False),
             (864,636,'Retained rough / rocky earth',1497,False))
    for x,y,title,base,custom in entries:
        d.text((x,y),title,font=LABEL,fill=(235,226,197))
        canvas.alpha_composite(field(base,custom),(x,y+40))
    d.text((28,1180),'Offline comparison, identical layout and scale. Source colors unchanged. No game files changed.',font=SMALL,fill=(196,201,194))
    canvas.convert('RGB').save(OUT/'terrain_comparison.png')
    detail=Image.new('RGBA',(1700,360),BG);d=ImageDraw.Draw(detail)
    for x,base,title in ((28,1345,'Dry grass: slope/single and flat macro pieces'),(864,1497,'Rough earth: slope/single and flat macro pieces')):
        d.text((x,20),title,font=LABEL,fill='white')
        detail.alpha_composite(samples(base),(x,70))
    d.text((28,265),'Each set has 152 frames. Tall dry tufts in the single/slope pieces are part of the original artwork.',font=LABEL,fill=(207,211,205))
    d.text((28,304),'Use source sprite dimensions and pivots; do not stretch the art to fit the shorter current tiles.',font=LABEL,fill=(207,211,205))
    detail.convert('RGB').save(OUT/'terrain_frame_details.png')
    print('Preview and validation written to',OUT)

if __name__=='__main__':
    main()
