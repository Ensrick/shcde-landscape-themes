"""Review previous green, warmer bare surface and matching 3D blades on top."""
from pathlib import Path
import sys,json,shutil,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/grass_additions_r2'
source=ROOT/'tools/compose_grass_additions_r1.py'
code=source.read_text(encoding='utf-8').rsplit("if __name__=='__main__':main()",1)[0]
code=code.replace('work/grass_additions_r1','work/grass_additions_r2').replace('work/oasis_harmony_r2','work/oasis_harmony_r3')
code=code.replace('Byzantine Grass Additions R1','Byzantine Grass Additions R2')
exec(compile(code,str(source),'exec'))
if '--prepare' in sys.argv:
    main();path=OUT/'plan.json';plan=json.loads(path.read_text());plan['families']={'oasis':plan['families']['oasis']}
    path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
elif '--calibrate' in sys.argv:
    main()
else:
    main()
    plan=json.loads((OUT/'plan.json').read_text());family=plan['families']['oasis'];lookup={r['id']:r for r in family['rows']}
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGBA',(1680,670),BG);d=ImageDraw.Draw(board)
    d.text((18,10),'Oasis — warmer yellow-green, with visible colour-matched 3D blades',font=font,fill='white')
    for col,(kind,label) in enumerate((('previous','Previous green + smaller clumps'),('bare','New warmer surface'),('new','New surface + matching blades'))):
        field=Image.new('RGBA',(544,320),BG)
        for r,c in order(8):
            off=88+((r//4)*2+c//4)*16+order(4).index((r%4,c%4));sid=457+off;meta=lookup[sid]
            if kind=='previous':path=ROOT/f'work/grass_additions_r1/frames/oasis/{sid:04d}.png'
            elif kind=='bare':path=ROOT/meta['source']
            else:path=OUT/f'frames/oasis/{sid:04d}.png'
            im=Image.open(path).convert('RGBA');px,py=meta['pivot']
            field.alpha_composite(im,(round(272+(c-r)*32-im.width*px),round(42+(r+c)*16-im.height*(1-py))))
        d.text((col*560+18,42),label,font=small,fill='white');board.alpha_composite(field,(col*560+8,70))
    sample=family['rows'][16];sid=sample['id']
    for col,(path,label) in enumerate(((ROOT/sample['source'],'Warm base — enlarged native pixels'),(OUT/f'frames/oasis/{sid:04d}.png','Combined — enlarged native pixels'),(OUT/f'renders/oasis/{sid}.png','Added vegetation — original 4× render'))):
        im=Image.open(path).convert('RGBA')
        if col<2:im=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
        x=col*560+145;d.text((col*560+18,419),label,font=small,fill='white');board.alpha_composite(im,(x,453))
    d.text((18,636),'PROPOSED — sparse spacing retained, colours set on models; flat native ground and alpha unchanged; not installed.',font=small,fill='white')
    board.convert('RGB').save(OUT/'yellow_green_blades_comparison.png')
    dest=Path.home()/'Downloads/Byzantine Grass Additions R2';dest.mkdir(exist_ok=True)
    shutil.copy2(OUT/'yellow_green_blades_comparison.png',dest/'yellow_green_blades_comparison.png')
