"""Finish R4 actual grass and show mesh-only evidence alongside soil composite."""
from pathlib import Path
import json,shutil
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/finish_flat_ground_r2.py'
code=source.read_text(encoding='utf-8').replace('custom_ground_flat_r2','custom_grass_mesh_r4')
code=code.replace('Byzantine Flat Sparse Ground R2','Byzantine Actual Grass R4')
code=code.replace('FLAT surface-scattered grass','actual 3D grass / flat soil')
code=code.replace('exec(compile(code,str(original)', "code=code.replace('3–4 short tufts per tile','Actual grass clumps — no cover texture')\nexec(compile(code,str(original)")
exec(compile(code,str(source),'exec'),{'__file__':str(source),'__name__':'actual_grass_finisher'})
OUT=ROOT/'work/custom_grass_mesh_r4'
specs=json.loads((ROOT/'tools/tile_land_macros_specs.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',20)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
board=Image.new('RGBA',(1120,860),'#373737');d=ImageDraw.Draw(board)
d.text((16,10),'Actual source grass — blades, clumps and their shadows',font=font,fill='white')
d.text((16,41),'Left: soil + model grass. Right: same grass with the soil hidden.',font=small,fill='white')
order=lambda n:sorted(((r,c) for r in range(n) for c in range(n)),key=lambda p:(sum(p),p[0]))
for col,mesh_only in enumerate((False,True)):
    field=Image.new('RGBA',(544,340),'#373737')
    for r,c in order(8):
        sid=393+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sp=specs[str(sid)]
        if mesh_only:
            tile=Image.open(OUT/'grass_only'/f'{sid}.png').convert('RGBA').resize((64,sp['h']),Image.Resampling.LANCZOS)
        else:tile=Image.open(OUT/'tile_land_macros'/f'{sid}.png').convert('RGBA')
        ax=272+(c-r)*32;ay=50+(r+c)*16
        field.alpha_composite(tile,(round(ax-64*sp['pivotX']),round(ay-sp['h']*(1-sp['pivotY']))))
    board.alpha_composite(field,(col*560+8,68))
    d.text((col*560+16,419),'4× render detail — not enlarged native pixels',font=small,fill='white')
    for k,sid in enumerate((305,309,325,333)):
        sp=specs[str(sid)]
        im=Image.open(OUT/('grass_only' if mesh_only else 'renders')/f'{sid}.png').convert('RGBA')
        px=col*560+40+(k%2)*260;py=465+(k//2)*150
        board.alpha_composite(im,(px,py+135-im.height));d.text((px,py+140),str(sid),font=small,fill='white')
d.text((16,831),'PROPOSED — no raised tiles, no painted cover patches; not installed.',font=small,fill='white')
board.convert('RGB').save(OUT/'actual_grass_evidence.png')
dest=Path.home()/'Downloads/Byzantine Actual Grass R4';dest.mkdir(exist_ok=True)
shutil.copy2(OUT/'actual_grass_evidence.png',dest/'actual_grass_evidence.png')
print('ACTUAL_GRASS_EVIDENCE '+str(OUT/'actual_grass_evidence.png'))
