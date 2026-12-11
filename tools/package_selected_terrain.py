"""Stage approved local terrain imports and olive LUT; never edits installed game assets.

Prerequisite: research_legacy_terrain.py crusader/stronghold --all-height-frames.
Native pixels stay in ignored work/ and build/. Run runtime/install.ps1 afterwards.
"""
from pathlib import Path
import hashlib
import json
import sys
import shutil
import argparse
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work/legacy_terrain'
OUT = ROOT / 'build/themes/byzantine/terrain'
GM = {'tile_land_macros': 55, 'tile_rocks8': 56, 'tile_land3': 12, 'tile_cliffs': 9,
      'tile_land8': 2, 'tile_chevrons': 3}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tone',choices=('original','approved_r7'),default='approved_r7')
    args=parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tone6=json.loads((ROOT/'art/terrain/review/tone_r6/tone_recipe.json').read_text()) if args.tone=='approved_r7' else None
    tone7=json.loads((ROOT/'art/terrain/review/contrast_r7/grass_recipe.json').read_text()) if tone6 else None
    reviewed={f['id']:f for family in tone7['families'].values() for f in family['files']} if tone7 else {}
    inv = {game: json.loads((WORK/game/'inventory.json').read_text())['sprites']
           for game in ('stronghold', 'crusader')}
    rows, records = [], []
    # Same shared rock family, average opaque stone colour. Preserve extra formation geometry.
    means = {}
    for game in inv:
        sums, pixels = np.zeros(3), 0
        for sid in range(65, 545):
            a = np.asarray(Image.open(WORK/game/'tile_rocks8'/f'{sid:04d}.png').convert('RGBA'))
            solid = a[a[:, :, 3] >= 250, :3]
            sums += solid.sum(axis=0); pixels += len(solid)
        means[game] = sums / pixels
    gains = means['stronghold'] / means['crusader']

    def add(game, group, sid, target_group, tid, native=False, tint=None):
        meta = inv[game][f'{group}/{sid}']
        source = WORK/game/group/f'{sid:04d}.png'
        image = Image.open(source).convert('RGBA')
        assert hashlib.sha256(image.tobytes()).hexdigest() == meta['rgba_sha256'], source
        assert list(image.size) == meta['size'] and meta['ppu'] == 64
        treatment=None
        if tone6 and target_group=='tile_land_macros':
            if tid in reviewed:
                candidate=ROOT/'work/landscape_tone_r7/terrain'/f'{tid:04d}.png'
                assert sha(candidate)==reviewed[tid]['output_sha256'],'Reviewed grass changed; regenerate and review'
                adjusted=Image.open(candidate).convert('RGBA')
                treatment='R6 brightness plus R7 saturation/contrast'
            elif 609<=tid<=760:
                # Rebuild from native source using the exact approved R6 curve.
                a=np.array(image);x=a[:,:,:3].astype(float)/255.
                lin=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
                gain=tone6['rough_linear_tone_gain'];lin=gain*lin/(1+(gain-1)*lin)
                rgb=np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055)
                a[:,:,:3]=np.clip(np.rint(rgb*255),0,255).astype('uint8')
                adjusted=Image.fromarray(a);treatment='Approved R6 rough earth, +30% mean luma'
                reference=Image.open(ROOT/'work/landscape_tone_r6/terrain'/f'{tid:04d}.png').convert('RGBA')
                assert adjusted.tobytes()==reference.tobytes(),'Rocky ground differs from approved preview'
            if treatment:
                assert adjusted.size==image.size and adjusted.getchannel('A').tobytes()==image.getchannel('A').tobytes()
                native=False
        file = '-'
        if not native:
            file = f'{target_group}/{tid:04d}.png'
            dest = OUT/file; dest.parent.mkdir(parents=True, exist_ok=True)
            if treatment:
                adjusted.save(dest)
            elif tint is None:
                shutil.copyfile(source, dest)
            else:
                a = np.array(image)
                a[:, :, :3] = np.clip(np.rint(a[:, :, :3].astype(float)*tint), 0, 255).astype('uint8')
                result = Image.fromarray(a)
                assert result.getchannel('A').tobytes() == image.getchannel('A').tobytes()
                result.save(dest)
        w, h = image.size; px, py = meta['pivot']
        rows.append([GM[target_group], tid, GM[group] if native else 0, sid if native else 0,
                     file, w, h, px, py, meta['ppu']])
        records.append({'target': [target_group, tid], 'source_game': game, 'source': [group, sid],
                        'source_rgba_sha256': meta['rgba_sha256'], 'native_reference': native,
                        'tone_treatment':treatment,
                        'rgb_gains_srgb': list(tint) if tint is not None else None})

    selection = json.loads((ROOT/'art/terrain/selection.json').read_text())
    for b in selection['blocks']:
        for offset in range(152):
            add(b['source_game'], 'tile_land_macros', b['source_first']+offset,
                'tile_land_macros', b['target_first']+offset, native=b['source_game']=='crusader')
    rocks = json.loads((ROOT/'art/terrain/rocks_selection.json').read_text())
    for entry in rocks['entries']:
        add('crusader', entry['source_group'], entry['source_id'], 'tile_rocks8', entry['target_id'], native=True)
    for sid in range(65, 545):
        add('stronghold', 'tile_rocks8', sid, 'tile_rocks8', sid)
    for sid in range(545, 741):
        add('crusader', 'tile_rocks8', sid, 'tile_rocks8', sid, tint=gains)
    for sid in range(1, 32):
        add('stronghold', 'tile_cliffs', sid, 'tile_cliffs', sid)
    # SH1 DE cliff 32 is a 64x46 bright-blue placeholder, not the 64x334 cliff
    # Crusader actually draws. Preserve Crusader's full silhouette and grade it
    # using the neighbouring bank's native SH1/Crusader colour relationship.
    bank_means={}
    for game in inv:
        total=np.zeros(3);count=0
        for sid in range(25,32):
            a=np.asarray(Image.open(WORK/game/'tile_cliffs'/f'{sid:04d}.png').convert('RGBA'))
            opaque=a[a[:,:,3]>=250,:3]
            total+=opaque.sum(axis=0);count+=len(opaque)
        bank_means[game]=total/count
    cliff_gains=bank_means['stronghold']/bank_means['crusader']
    add('crusader','tile_cliffs',32,'tile_cliffs',32,tint=cliff_gains)
    # The slope tops and height side faces are distinct from macro flat ground.
    # Source height may include extra grass: retain source rect/pivot, never
    # squash it into the shorter desert tile. All share the same base anchor.
    for group in ('tile_land8','tile_chevrons'):
        for sid in range(1,513):
            a=inv['stronghold'][f'{group}/{sid}'];b=inv['crusader'][f'{group}/{sid}']
            assert a['size'][0]==b['size'][0]==64 and a['ppu']==b['ppu']==64
            assert max(abs(a['size'][i]*a['pivot'][i]-b['size'][i]*b['pivot'][i]) for i in (0,1))<.001
            add('stronghold',group,sid,group,sid)
    assert len(rows) == 2404 and len({(r[0], r[1]) for r in rows}) == 2404
    (OUT/'frames.tsv').write_text('# targetGM\ttargetID\tsourceGM\tsourceID\tfile\tw\th\tpivotX\tpivotY\tppu\n' +
                                 '\n'.join('\t'.join(map(str, r)) for r in rows)+'\n', encoding='utf-8')

    # Duplicate the full native atlas to retain its exact UVs for the native foliage mask.
    sys.path.insert(0, str(ROOT.parent/'ranger-sprite-prototype/.deps'))
    import UnityPy
    asset = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Stronghold Crusader Definitive Edition\Stronghold Crusader Definitive Edition_Data\resources.assets')
    env = UnityPy.load(str(asset))
    sprite = next(o.read() for o in env.objects if o.type.name == 'Sprite' and o.peek_name() == 'Tree_Chestnut-12')
    tex = sprite.m_RD.texture.read()
    image = tex.image.convert('RGBA')
    assert image.size == (4096, 8192)
    olive_gains = tone6['olive_gains_srgb'] if tone6 else [.546, .574, .560]
    lut = [round(i*g) for g in olive_gains for i in range(256)]
    darker = image.convert('RGB').point(lut).convert('RGBA')
    darker.putalpha(image.getchannel('A'))
    assert darker.getchannel('A').tobytes() == image.getchannel('A').tobytes()
    darker.save(OUT/'olive_atlas.png')
    files = [{'path': 'frames.tsv', 'sha256': sha(OUT/'frames.tsv')},
             {'path': 'olive_atlas.png', 'sha256': sha(OUT/'olive_atlas.png')}]
    files += [{'path': r[4], 'sha256': sha(OUT/r[4])} for r in rows if r[4] != '-']
    refs=sum(r[4]=='-' for r in rows)
    manifest = {'schema':'landscape_selected_terrain/1', 'entries':len(rows),'tone_round':args.tone,
                'private_pngs':len(rows)-refs, 'native_references':refs,
                'extra_crusader_rock_gains_srgb':list(gains), 'olive_gains_srgb':olive_gains,
                'cliff32_fallback_gains_srgb':list(cliff_gains),
                'height_frames':{'tile_land8':512,'tile_chevrons':512},
                'excluded_placeholder':{'game':'stronghold','group':'tile_cliffs','id':32,
                    'reason':'bright-blue 64x46 placeholder; native Crusader 64x334 cliff retained and graded'},
                'olive_atlas_size':list(image.size), 'olive_source_texture':tex.m_Name,
                'olive_source_rgba_sha256':hashlib.sha256(image.tobytes()).hexdigest(),
                'olive_frames':148, 'local_only':True, 'files':files, 'provenance':records}
    (OUT/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('files','provenance')}, indent=2))

if __name__ == '__main__':
    main()
