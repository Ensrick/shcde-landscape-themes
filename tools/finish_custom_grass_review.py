"""Finish isolated Blender grass renders and compare with installed custom Earth.

Writes only ignored work/custom_grass_sparse_r1 and a Downloads review copy.
Original renderer/finisher, staged theme and installed game files stay untouched.
"""
from pathlib import Path
import hashlib,json,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/custom_grass_sparse_r1'
finish=ROOT/'tools/finish_frames.py'
code=finish.read_text(encoding='utf-8')
code=code.replace('src = os.path.join(ROOT, "work", "renders", TYPE)', 'src = os.path.join(ROOT, "work", "custom_grass_sparse_r1", "renders")')
code=code.replace('out_dir = os.path.join(ROOT, "build", "themes", THEME, "tile_land_macros")', 'out_dir = os.path.join(ROOT, "work", "custom_grass_sparse_r1", "tile_land_macros")')
code=code.replace('man_path = os.path.join(ROOT, "build", "themes", THEME, "manifest.json")', 'man_path = os.path.join(ROOT, "work", "custom_grass_sparse_r1", "manifest.json")')
original_argv=sys.argv;sys.argv=['finish_frames.py','earth','--ss','4']
exec(compile(code,str(finish),'exec'),{'__file__':str(finish),'__name__':'isolated_grass_finisher'})
sys.argv=original_argv
receipt=json.loads((ROOT/'runtime/installed.json').read_text(encoding='utf-8-sig'))
installed=Path(receipt['game'])/'BepInEx/plugins/LandscapeThemes/themes/byzantine'
specs=json.loads((ROOT/'tools/tile_land_macros_specs.json').read_text())
candidate=OUT/'tile_land_macros'
ids=sorted(int(p.stem) for p in candidate.glob('*.png'))
coverage=[];hashes={}
for sid in ids:
    im=Image.open(candidate/f'{sid}.png').convert('RGBA');sp=specs[str(sid)]
    assert im.size==(sp['w'],sp['h'])
    grass=Image.open(OUT/'grass_only'/f'{sid}.png').convert('RGBA')
    alpha=np.asarray(grass.getchannel('A').resize(im.size,Image.Resampling.BOX))
    diamond=np.zeros((im.height,64),bool)
    for j in range(32):
        w=4*(j+1) if j<16 else 4*(32-j)
        diamond[im.height-1-j,32-w//2:32+w//2]=True
    assert np.all(np.asarray(im)[:,:,3][diamond]==255)
    fraction=float(np.mean(alpha[diamond])/255)
    coverage.append({'id':sid,'grass_coverage_fraction':fraction,'nonempty_grass_pixels':int(np.sum(alpha[diamond]>16)),'same_native_dimensions':True,'diamond_opaque':True})
    hashes[str(sid)]=hashlib.sha256((candidate/f'{sid}.png').read_bytes()).hexdigest()

def get(sid,after):
    p=candidate/f'{sid}.png' if after else installed/'tile_land_macros'/f'{sid}.png'
    assert p.exists(),p
    return Image.open(p).convert('RGBA')

def order(n):return sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
def field(after):
    N=8;im=Image.new('RGBA',(544,330),'#3a3a3a')
    for r,c in order(N):
        # Complete four distinct macros once all 152 frames have been rendered.
        pattern=(r//4)*2+c//4 if len(ids)==152 else 0
        sid=393+pattern*16+order(4).index((r%4,c%4))
        tile=get(sid,after);sp=specs[str(sid)]
        ax=272+(c-r)*32;ay=48+(r+c)*16
        im.alpha_composite(tile,(round(ax-tile.width*sp['pivotX']),round(ay-tile.height*(1-sp['pivotY']))))
    return im

font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',22)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
board=Image.new('RGBA',(1120,700),'#3a3a3a');d=ImageDraw.Draw(board)
d.text((16,10),'Custom Earth — installed / shorter, spaced grass tufts',font=font,fill='white')
for col,after in enumerate((False,True)):
    x=col*560;d.text((x+16,48),'Installed 0.2.6' if not after else 'PROPOSED — 3–4 short tufts per tile',font=small,fill='white')
    board.alpha_composite(field(after),(x+8,78))
    d.text((x+16,435),'Raised singles — native-size sprites, enlarged 3× for review',font=small,fill='white')
    for k,sid in enumerate((305,309,325,333)):
        im=get(sid,after).resize((192,specs[str(sid)]['h']*3),Image.Resampling.NEAREST)
        # Display two rows to keep individual tiles legible.
        px=x+30+(k%2)*256;py=470+(k//2)*100
        board.alpha_composite(im,(px,py+85-im.height));d.text((px,py+85),str(sid),font=small,fill='white')
d.text((16,677),'Offline preview; installed files unchanged. All tiles keep the native 64px width, height and ground anchor.',font=small,fill='white')
board.convert('RGB').save(OUT/'comparison.png')
assert all(c['nonempty_grass_pixels']>0 for c in coverage),'At least one rendered tile has no visible grass'
recipe=json.loads((OUT/'recipe.json').read_text())
report={'state':'PROPOSED','frames':len(ids),'scope':'Custom Earth only; stone variant and adjacent terrain pending',
        'coverage_min':min(c['grass_coverage_fraction'] for c in coverage),'coverage_mean':float(np.mean([c['grass_coverage_fraction'] for c in coverage])),
        'coverage_max':max(c['grass_coverage_fraction'] for c in coverage),'checks':coverage,'candidate_sha256':hashes,
        'blade_height_min_px':min(p['blade_height_pixels'] for p in recipe['placements']),
        'blade_height_max_px':max(p['blade_height_pixels'] for p in recipe['placements']),
        'finisher_sha256':hashlib.sha256(finish.read_bytes()).hexdigest(),'installed_version':receipt['version'],'game_changed':False}
(OUT/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
dest=Path.home()/'Downloads/Byzantine Short Sparse Grass R1';dest.mkdir(exist_ok=True)
for name in ('comparison.png','recipe.json','checks.json','prototype_inventory.json'):shutil.copy2(OUT/name,dest/name)
print(json.dumps({k:v for k,v in report.items() if k not in ('checks','candidate_sha256')}) )
