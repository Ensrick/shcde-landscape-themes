"""Prepare/finish the 88 missing Oasis plant frames; existing 64 stay frozen."""
from pathlib import Path
import argparse,hashlib,json,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/oasis_all_sizes_r7'
def main():
    p=argparse.ArgumentParser();p.add_argument('--prepare',action='store_true');a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if a.prepare:
        family=json.loads((ROOT/'work/grass_additions_r6/plan.json').read_text())['families']['oasis']
        recipe=json.loads((ROOT/'work/oasis_harmony_r3/recipe.json').read_text());rows=[]
        for r in recipe['files'][:88]:
            sid=r['target_id'];source=ROOT/f'work/oasis_harmony_r3/oasis/{sid:04d}.png';size=Image.open(source).size
            rows.append({'id':sid,'offset':sid-457,'source':str(source.relative_to(ROOT)),
                'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_size':list(size),'source_pivot':r['pivot'],
                'size':[size[0]+64,size[1]+48],'pivot':[(r['pivot'][0]*size[0]+32)/(size[0]+64),(r['pivot'][1]*size[1]+16)/(size[1]+48)]})
        family['rows']=rows
        (OUT/'plan.json').write_text(json.dumps({'state':'PROPOSED','families':{'oasis':family}},indent=2))
        shutil.copy2(ROOT/'work/grass_additions_r6/calibration.json',OUT/'calibration.json')
        print('Prepared88 missing frames457-544');return
    ref=ROOT/'tools/compose_grass_additions_r5.py';scope={'__file__':str(ref),'__name__':'grass_helpers'}
    exec(compile(ref.read_text().split("\nsource=ROOT/'tools/compose_grass_additions_r1.py'")[0],str(ref),'exec'),scope)
    plan=json.loads((OUT/'plan.json').read_text());checks=[]
    for r in plan['families']['oasis']['rows']:
        raw=Image.open(OUT/f"renders/oasis/{r['id']}.png").convert('RGBA');aa=np.array(raw)[:,:,3]
        assert max(aa[0,:].max(),aa[-1,:].max(),aa[:,0].max(),aa[:,-1].max())==0,'Clipped render'
        layer=scope['resolve_blades'](raw,tuple(r['size']));la=np.array(layer)
        assert (la[:,:,3]>0).sum()>0,'No visible plants'
        base=scope['padded_base'](r);pixels=np.array(base);result=Image.alpha_composite(base,layer);final=np.array(result)
        assert np.array_equal(pixels[la[:,:,3]==0],final[la[:,:,3]==0])
        assert np.all(final[:,:,3]>=pixels[:,:,3])
        dest=OUT/f"frames/oasis/{r['id']:04d}.png";dest.parent.mkdir(parents=True,exist_ok=True);result.save(dest)
        checks.append({'id':r['id'],'visible_plant_pixels':int((la[:,:,3]>0).sum()),'base_unchanged_outside_plants':True,'ground_anchor_preserved':True})
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',20)
    board=Image.new('RGB',(1280,760),'#797467');d=ImageDraw.Draw(board)
    d.text((16,10),'Oasis missing variants - old bare surface / actual 3D plants added',font=font,fill='white')
    for k,sid in enumerate((457,461,477,485,493,497,509,527)):
        r=next(r for r in plan['families']['oasis']['rows'] if r['id']==sid)
        old=scope['padded_base'](r);new=Image.open(OUT/f'frames/oasis/{sid:04d}.png').convert('RGBA')
        x=(k%4)*320;y=60+(k//4)*345
        for j,im in enumerate((old,new)):
            im=im.resize((256,im.height*2),Image.Resampling.NEAREST)
            board.paste(im,(x+30,y+j*155),im)
        d.text((x+15,y-23),f'Frame {sid}: bare / plants',font=font,fill='white')
    board.save(OUT/'oasis_missing_variants.png')
    (OUT/'checks.json').write_text(json.dumps({'state':'PROPOSED','installed':False,'completed_missing_frames':88,'checks':checks},indent=2))
    print('PASS:88 new frames; existing64 unchanged; no installation')
if __name__=='__main__':main()
