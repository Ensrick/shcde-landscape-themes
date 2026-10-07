"""Independent approved-tree table, sprite pixel, pivot and preserved-art audit."""
from pathlib import Path
import json,hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ART=ROOT/'art/kermes_oak/release/r3/package'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((ART/'manifest.json').read_text())
for rel,digest in manifest['files'].items():assert sha(ART/rel)==digest,rel
images={}
def read_table(path,root,count):
    result={}
    for row in path.read_text(encoding='utf-8').splitlines():
        if not row or row.startswith('#'):continue
        c=row.split('\t');assert len(c)==13 and c[0]=='kermes01' and c[1]=='70' and c[10:12]==['64','Plain']
        key=int(c[12]),int(c[2]);assert key not in result
        png=root/c[3]
        if png not in images:images[png]=Image.open(png).convert('RGBA')
        atlas=images[png];x,y,w,h=map(int,c[4:8]);px,py=map(float,c[8:10])
        assert 0<=x<x+w<=atlas.width and 0<=y<y+h<=atlas.height and 0<=px<=1 and 0<=py<=1
        crop=atlas.crop((x,atlas.height-y-h,x+w,atlas.height-y));assert crop.getchannel('A').getbbox()
        result[key]=(hashlib.sha256(crop.tobytes()).hexdigest(),w,h,px,py)
    assert set(result)=={(a,i) for a in (45,135,225,315) for i in range(count)}
    return result
native=read_table(ART/'trees.tsv',ART,148);falls=read_table(ART/'falls.tsv',ART,196)
old=ROOT/'art/kermes_oak/candidate/r1';original=read_table(old/'trees.tsv',old,148)
model=json.loads((ROOT/'work/kermes_oak_r3/manifest.json').read_text())
unchanged=0
for spec in model['frames']:
    if spec['mode']=='fall':continue
    for angle in (45,135,225,315):
        assert native[angle,spec['id']]==original[angle,spec['id']],('Unrelated frame changed',angle,spec['id'])
        unchanged+=1
for band,start in enumerate((100,117,129,139)):
    steps=[0,12,18,24,30,34,40,48] if band<3 else [0,12,24,34,40,48]
    for angle in (45,135,225,315):
        for phase,sample in enumerate(steps):assert native[angle,start+phase]==falls[angle,band*49+sample]
        assert falls[angle,band*49+48]==falls[angle,band*49+46],('Endpoint changed between24 and25',band,angle)
report={'pass':True,'native_frames_checked':len(native),'dense_fall_frames_checked':len(falls),'unchanged_r1_crops_and_pivots':unchanged,'native_fall_rows_match_dense_samples':True,'source_scene_sha256':manifest['source_scene_sha256'],'author_game_QA':'pending'}
(ART.parent/'export_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
