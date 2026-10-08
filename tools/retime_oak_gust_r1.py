"""Change GIF delays only: slower oak gust, unchanged decoded pixels/poses."""
from pathlib import Path
import hashlib,json,struct,sys
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
SOURCE=ROOT/'art/kermes_oak/review/wind_r4'
OUT=ROOT/'art/kermes_oak/review/wind_r4_timing_r1'
FACTOR=1.4
sha=lambda b:hashlib.sha256(b).hexdigest()

def retime(data):
    assert data[:6] in (b'GIF87a',b'GIF89a')
    result=bytearray(data)
    packed=data[10]
    pos=13+(3*2**((packed&7)+1) if packed&128 else 0)
    delays=[]; changed=set()
    def subblocks(p):
        while True:
            assert p<len(data)
            count=data[p];p+=1
            if not count:return p
            p+=count;assert p<=len(data)
    while pos<len(data):
        tag=data[pos]
        if tag==0x3b:
            assert pos==len(data)-1
            break
        if tag==0x21:
            if data[pos+1]==0xf9:
                assert data[pos+2]==4 and data[pos+7]==0
                old=struct.unpack_from('<H',data,pos+4)[0]
                assert old>0
                new=round(old*FACTOR);assert 0<new<=65535
                struct.pack_into('<H',result,pos+4,new)
                changed.update((pos+4,pos+5))
                delays.append({'offset':pos+4,'source_centiseconds':old,'target_centiseconds':new})
            pos=subblocks(pos+2)
        elif tag==0x2c:
            packed=data[pos+9]
            pos+=10+(3*2**((packed&7)+1) if packed&128 else 0)
            pos=subblocks(pos+1)  # skip LZW code-size byte
        else:raise ValueError(f'Unexpected GIF block {tag:x} at {pos}')
    assert delays and {i for i,(a,b) in enumerate(zip(data,result)) if a!=b}<=changed
    return bytes(result),delays

def decoded(path):
    rows=[]
    with Image.open(path) as im:
        for i in range(im.n_frames):
            im.seek(i)
            rows.append((sha(im.convert('RGBA').tobytes()),im.info['duration']))
    return rows

def main():
    review=json.loads((SOURCE/'review.json').read_text(encoding='utf-8'))
    source=SOURCE/'wind_gust_four_views.gif'
    raw=source.read_bytes();assert sha(raw)==review['outputs'][source.name]
    inputs={'tools/retime_oak_gust_r1.py':sha(Path(__file__).read_bytes()),
            source.relative_to(ROOT).as_posix():sha(raw)}
    proof=check({'input_sha256':inputs})
    assert len(review['gust_order'])==25 and review['gust_order'][0]==review['gust_order'][-1]
    OUT.mkdir(parents=True,exist_ok=True)
    target=OUT/'wind_gust_slower_four_views.gif'
    data,delays=retime(raw);target.write_bytes(data)
    before,after=decoded(source),decoded(target)
    assert len(before)==len(after) and all(a[0]==b[0] for a,b in zip(before,after))
    assert all(round(a[1]*FACTOR)==b[1] for a,b in zip(before,after))
    assert after[0][0]==after[-1][0]
    growth=SOURCE/'wind_all_growth.gif'
    assert sha(growth.read_bytes())==review['outputs'][growth.name]
    record={'state':'PROPOSED timing preview','source_review':'art/kermes_oak/review/wind_r4/review.json',
            'scene_sha256':review['scene_sha256'],'author_direction':'Gust is a little fast, the baby trees?',
            'input_sha256':inputs,'provenance':proof,'outputs':{target.name:sha(data)},
            'delay_factor':FACTOR,'speed_relative_to_previous':1/FACTOR,
            'source_total_ms':sum(a[1] for a in before),'target_total_ms':sum(a[1] for a in after),
            'decoded_frame_count':len(after),'every_decoded_frame_identical':True,
            'only_gif_delay_bytes_changed':True,'closed_loop':True,'delay_blocks':delays,
            'growth_review':'art/kermes_oak/review/wind_r4/wind_all_growth.gif',
            'growth_stages':['sapling','young','medium','mature'],
            'baby_tree_motion':'Already rendered with root-pinned wind in all four directions; geometry unchanged.',
            'native_timing_modified':False,'installed':False,
            'remaining':'Carry approved slower gust target through native playback/export and verify actual game speed; L-26 open.'}
    (OUT/'review.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('OAK_SLOWER_GUST_READY',record['source_total_ms'],record['target_total_ms'],len(after))

if __name__=='__main__':main()
