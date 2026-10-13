"""Finish and append native boar variant2, preserving the entire installed R5 bank."""
from pathlib import Path
import argparse,json,hashlib,math,sys
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import animal_visual_r4_review as r4
from animal_tone_r5 import finish as tone
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.work=a.work.resolve();a.out=a.out.resolve()
    assert not a.out.exists(),'never reuse partial or stale bank'
    inp=json.loads((a.work/'inputs.json').read_bytes());raw=a.work/'raw_a'
    render=json.loads((raw/'render.json').read_bytes());assert render['inputs_sha256']==sha(a.work/'inputs.json')
    assert render['full'] and len(render['rows'])==944
    plan=json.loads((ROOT/inp['plan']).read_bytes());assert sha(ROOT/inp['plan'])==inp['plan_sha256']
    r4.load_helpers(ROOT.parent/inp['troop_finisher'],inp['project_inputs'][inp['troop_finisher']])
    finished=a.work/('finished_'+a.out.name);finished.mkdir(exist_ok=False);frames={};rows=[]
    for row in render['rows']:
        assert row['species']=='boar' and abs(row['turntable_deg']-(3-row['facing'])*45)<1e-4
        im,bounds=r4.finish(raw,row,inp);im=tone(im);path=finished/row['image'];im.save(path)
        key=(row['clip'],row['phases'],row['facing'],row['phase']);assert key not in frames
        frames[key]=path;rows.append({**row,'finished_sha256':sha(path),'bounds':list(bounds)})
        if len(rows)%100==0:print('BOAR_FINISH',len(rows),flush=True)
    native_path=ROOT/'art/animals/visual_r4/native_metadata.json';native=json.loads(native_path.read_bytes())['records']
    base=ROOT/'runtime/releases/animals_r5/animals';base_receipt=json.loads((base/'export.json').read_bytes())
    for name,digest in base_receipt['files_sha256'].items():assert sha(base/name)==digest
    table=(base/'frames.tsv').read_text().splitlines();original_rows=table[1:]
    a.out.mkdir(parents=True);pending=[];pages=[];atlas=None;x=y=rowh=0;dedup={};expected={};edge=2048
    def flush():
        nonlocal atlas,x,y,rowh,pending
        if atlas is None:return
        name='boar_r6_'+str(len(pages)).zfill(2)+'.png';atlas.save(a.out/name);pages.append(name)
        for key,rect,pivot,digest in pending:
            table.append('\t'.join(map(str,[*key,name,*rect,*pivot])))
            expected[key]=(name,*rect,*pivot,digest)
        atlas=None;x=y=rowh=0;pending=[]
    for band in plan['bands']:
        if band['species']!='boar':continue
        assert band['bank']=='body_hyena' and band['carrier']==87 and band['variant']==2
        for phase in range(band['phases']):
            for facing in range(8):
                n=band['start']+phase*8+facing;normal=native.get('body_hyena-'+str(n))
                if normal is None:continue
                im=Image.open(frames[(band['clip'],band['phases'],facing,phase)]).convert('RGBA')
                for alt in [False,True]:
                    metadata=native.get('body_hyena-'+str(n)+('x' if alt else ''))
                    if metadata is None:continue
                    pixels=im.copy();ax,ay=128,192
                    if alt:
                        removed=normal['pivot'][1]*normal['height']-metadata['pivot'][1]*metadata['height']
                        if removed>0:ImageDraw.Draw(pixels).rectangle((0,max(0,math.floor(ay-removed)),256,256),fill=(0,0,0,0))
                    box=pixels.getchannel('A').getbbox();assert box and box[0]>0 and box[1]>0 and box[2]<256 and box[3]<256
                    left=min(box[0],ax)-2;top=min(box[1],ay)-2;right=max(box[2],ax+1)+2;bottom=max(box[3],ay+1)+2
                    pixels=pixels.crop((left,top,right,bottom));w,h=pixels.size;digest=hashlib.sha256(pixels.tobytes()).hexdigest()
                    key=(87,222,n+1,int(alt),2);assert key not in expected
                    pivot=(round((ax-left)/w,7),round(1-(ay-top)/h,7));sig=(digest,w,h,*pivot)
                    if sig in dedup:
                        name,dx,dy=dedup[sig];table.append('\t'.join(map(str,[*key,name,dx,dy,w,h,*pivot])))
                        expected[key]=(name,dx,dy,w,h,*pivot,digest);continue
                    if atlas is None:atlas=Image.new('RGBA',(edge,edge))
                    if x+w>edge:x=0;y+=rowh;rowh=0
                    if y+h>edge:flush();atlas=Image.new('RGBA',(edge,edge))
                    name='boar_r6_'+str(len(pages)).zfill(2)+'.png';dedup[sig]=(name,x,y)
                    atlas.paste(pixels,(x,y));pending.append((key,(x,y,w,h),pivot,digest));x+=w+2;rowh=max(rowh,h+2)
    flush();assert table[1:len(original_rows)+1]==original_rows
    # Every actual packed key must decode to the expected image, dimensions and pivot.
    decoded={};verified=set()
    for line in table[len(original_rows)+1:]:
        v=line.split('\t');key=tuple(map(int,v[:5]));assert key not in verified;verified.add(key)
        name,x,y,w,h,px,py,digest=expected[key]
        if name not in decoded:decoded[name]=Image.open(a.out/name).convert('RGBA')
        pixels=decoded[name].crop((x,y,x+w,y+h))
        assert hashlib.sha256(pixels.tobytes()).hexdigest()==digest
        assert v[5]==name and tuple(map(int,v[6:10]))==(x,y,w,h) and tuple(map(float,v[10:12]))==(px,py)
    assert verified==set(expected)
    (a.out/'frames.tsv').write_text('\n'.join(table)+'\n',encoding='utf-8',newline='\n')
    receipt={'state':'RENDERED; native behavior/live QA pending','original_keys':7792,'boar_keys':len(verified),
             'total_keys':7792+len(verified),'raw_frames':944,'new_atlases':pages,'pixelsPerUnit':80,
             'inputs_sha256':sha(a.work/'inputs.json'),'renderer_sha256':render['renderer_sha256'],
             'packer_sha256':sha(Path(__file__)),'originalR5ExportSha256':sha(base/'export.json'),
             'native_metadata_sha256':sha(native_path),'boar_roundtrip_keys':len(verified),
             'files_sha256':{name:sha(a.out/name) for name in [*pages,'frames.tsv']},'rows':rows}
    (a.out/'export.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('BOAR_PACK_OK',len(verified),flush=True)

if __name__=='__main__':main()
