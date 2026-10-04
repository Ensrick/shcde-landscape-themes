"""Finish R5 and show R4/R5 at equal scale, with actual blade detail."""
from pathlib import Path
import json,shutil,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
recipe=json.loads((ROOT/'work/custom_grass_short_r5/recipe.json').read_text())
assert all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest for path,digest in recipe['input_hashes'].items()),'Source changed after render; rerender the frozen candidate'
source=ROOT/'tools/finish_grass_mesh_r4.py'
code=source.read_text(encoding='utf-8').replace('custom_grass_mesh_r4','custom_grass_short_r5')
code=code.replace('Byzantine Actual Grass R4','Byzantine Short Dry Grass R5')
exec(compile(code,str(source),'exec'),{'__file__':str(source),'__name__':'short_dry_grass_finisher'})
OUT=ROOT/'work/custom_grass_short_r5';specs=json.loads((ROOT/'tools/tile_land_macros_specs.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',20);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
board=Image.new('RGBA',(1120,860),'#373737');d=ImageDraw.Draw(board)
d.text((16,10),'Actual 3D grass — shorter, spread out, much drier and brown',font=font,fill='white')
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
for col,folder in enumerate(('custom_grass_mesh_r4','custom_grass_short_r5')):
    path=ROOT/'work'/folder
    d.text((col*560+16,44),'Previous R4' if col==0 else 'Proposed R5 — short, spaced, dry brown',font=small,fill='white')
    field=Image.new('RGBA',(544,340),'#373737')
    for r,c in order(8):
        sid=393+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sp=specs[str(sid)]
        tile=Image.open(path/'tile_land_macros'/f'{sid}.png').convert('RGBA')
        ax=272+(c-r)*32;ay=50+(r+c)*16
        field.alpha_composite(tile,(round(ax-64*sp['pivotX']),round(ay-sp['h']*(1-sp['pivotY']))))
    board.alpha_composite(field,(col*560+8,68))
    d.text((col*560+16,419),'Same frames, same 4× render scale',font=small,fill='white')
    for k,sid in enumerate((305,309,325,333)):
        im=Image.open(path/'renders'/f'{sid}.png').convert('RGBA')
        px=col*560+40+(k%2)*260;py=465+(k//2)*150
        board.alpha_composite(im,(px,py+135-im.height));d.text((px,py+140),str(sid),font=small,fill='white')
d.text((16,831),'PROPOSED — flat soil and original camera preserved; actual grass meshes; not installed.',font=small,fill='white')
board.convert('RGB').save(OUT/'short_dry_comparison.png')
dest=Path.home()/'Downloads/Byzantine Short Dry Grass R5';dest.mkdir(exist_ok=True)
shutil.copy2(OUT/'short_dry_comparison.png',dest/'short_dry_comparison.png')
print('SHORT_DRY_PREVIEW '+str(OUT/'short_dry_comparison.png'))
