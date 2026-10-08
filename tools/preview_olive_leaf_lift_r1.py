"""Local-only leaf-mask refinement of the installed olive atlas; never installs.

Native textures are Firefly assets. Do not distribute the input/output atlas.
Unity texture previews MUST be alpha-composited onto a solid background: some
transparent BC7 pixels contain unrelated RGB that image viewers expose.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'ranger-sprite-prototype/.deps'))
import UnityPy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check

EXPECTED_INSTALLED = 'cb337d00df54f29adba8c4f56181aa2b7f5b0218924e153a3d6cfe58b86c0927'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--output', type=Path, default=ROOT/'work/olive_leaf_lift_r1')
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    own = Path(__file__).resolve()
    preflight = check({'input_sha256': {own.relative_to(ROOT).as_posix(): sha(own)}})
    installed = args.game/'BepInEx/plugins/LandscapeThemes/themes/byzantine/terrain/olive_atlas.png'
    assert sha(installed) == EXPECTED_INSTALLED, 'Installed baseline changed; audit it first'
    source = args.game/'Stronghold Crusader Definitive Edition_Data/resources.assets'
    env = UnityPy.load(str(source))
    sprites = sorted((o.read() for o in env.objects if o.type.name == 'Sprite'
                      and (o.peek_name() or '').startswith('Tree_Chestnut-')),
                     key=lambda s: int(s.m_Name.rsplit('-', 1)[1]))
    assert len(sprites) == 148
    mat = next(o.read() for o in env.objects if o.type.name == 'Material'
               and o.peek_name() == 'Foliage')
    mask = next(v.m_Texture.read() for k,v in mat.m_SavedProperties.m_TexEnvs
                if k == '_TeamMask')
    assert mask.m_Name == 'treeSprites_m'
    original = Image.open(installed).convert('RGBA')
    assert original.size == (4096,8192)
    assert (mask.m_Width,mask.m_Height) == (1024,2048)
    native_mask = np.asarray(mask.image.convert('RGB')).astype(np.int16)
    # Native leaf regions are monochrome; trunk is black and atlas background
    # is blue (128,128,255). Exclude the blue channel-coded background explicitly.
    gray = native_mask.max(axis=2)-native_mask.min(axis=2) <= 12
    leaf = np.where(gray & (native_mask[:,:,0] >= 24), native_mask[:,:,0], 0).astype('uint8')
    weights = Image.fromarray(leaf).resize(original.size, Image.Resampling.BILINEAR)
    before = np.asarray(original)
    after = before.copy()
    used = np.zeros(before.shape[:2], dtype='bool')
    records = []
    for s in sprites:
        rect = s.m_RD.textureRect
        assert all(float(v).is_integer() for v in (rect.x,rect.y,rect.width,rect.height))
        x,y,w,h = map(int,(rect.x,rect.y,rect.width,rect.height))
        box = (x,original.height-y-h,x+w,original.height-y)
        l,t,r,b = box
        crop = before[t:b,l:r]
        weight = np.asarray(weights.crop(box))/255.
        weight = np.where(crop[:,:,3] >= 128, weight, 0)
        selected = weight > 0
        used[t:b,l:r] |= selected
        rgb = np.minimum(np.rint(crop[:,:,:3].astype(float)*(1+.08*weight[:,:,None])),255).astype('uint8')
        # Always calculate from the installed baseline, never compound overlaps.
        after[t:b,l:r,:3] = np.where(selected[:,:,None],rgb,after[t:b,l:r,:3])
        records.append({'name':s.m_Name,'box':box,'leaf_pixels':int(selected.sum())})
    assert np.array_equal(after[:,:,3],before[:,:,3]), 'Alpha changed'
    assert np.array_equal(after[~used],before[~used]), 'Nonleaf pixels changed'
    assert used.sum() > 0
    candidate = args.output/'olive_atlas_leaf_lift_r1.png'
    Image.fromarray(after).save(candidate)
    assert sha(installed) == EXPECTED_INSTALLED, 'Source unexpectedly changed'
    board = Image.new('RGB',(800,740),(80,85,75))
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    draw.text((16,12),'Olive leaves only: installed / modest +8% mask-weighted lift',font=font,fill='white')
    for row,idx in enumerate((12,62,112)):
        record = next(q for q in records if q['name'] == f'Tree_Chestnut-{idx}')
        draw.text((18,55+row*215),f'Native frame {idx} (cut/harvest states included)',font=font,fill='white')
        for col,a in enumerate((before,after)):
            l,t,r,b = record['box'];im=Image.fromarray(a[t:b,l:r])
            board.paste(im,(col*400+40,82+row*215),im)
    draw.text((16,715),'Native texture pixels; live foliage palette/shader tint is not simulated.',font=font,fill='white')
    board.save(args.output/'olive_leaf_comparison.png')
    report = {'status':'PROPOSED; not installed','recipe':'native monochrome leaf mask; 8% RGB lift weighted by mask',
              'installed_atlas_sha256':EXPECTED_INSTALLED,'candidate_sha256':sha(candidate),
              'native_resources_assets_sha256':sha(source),
              'native_mask_rgba_sha256':hashlib.sha256(mask.image.convert('RGBA').tobytes()).hexdigest(),
              'sprite_count':len(records),'modified_pixels':int(np.any(after!=before,axis=2).sum()),
              'alpha_unchanged':True,'outside_leaf_mask_unchanged':True,'installed_files_modified':False,
              'provenance_preflight':preflight,'sprites':records}
    (args.output/'checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='sprites'},indent=2))


if __name__ == '__main__':
    main()
