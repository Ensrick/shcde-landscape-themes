"""Verify, extract and register the author-provided oak before Blender import."""
from pathlib import Path
import argparse, hashlib, json, zipfile

ROOT = Path(__file__).resolve().parents[1]
def main():
    p = argparse.ArgumentParser(); p.add_argument('archive', type=Path); a=p.parse_args()
    receipt=json.loads((ROOT/'docs/assets/animated_oak_intake_2026-10-07.json').read_text())
    assert hashlib.sha256(a.archive.read_bytes()).hexdigest()==receipt['sha256']
    destination=ROOT/'assets_src/animated_oak_trees'; destination.mkdir(parents=True,exist_ok=True)
    files=[]
    with zipfile.ZipFile(a.archive) as archive:
        assert set(archive.namelist())=={r['path'] for r in receipt['files']}
        for r in receipt['files']:
            target=(destination/r['path']).resolve(); assert target.is_relative_to(destination.resolve())
            data=archive.read(r['path']); assert len(data)==r['bytes']
            assert hashlib.sha256(data).hexdigest()==r['sha256']
            if target.exists(): assert target.read_bytes()==data
            else: target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(data)
            files.append(dict(r,path=target.relative_to(ROOT).as_posix()))
    registry_path=ROOT/'docs/assets/landscape_assets.json'; registry=json.loads(registry_path.read_text())
    record={'id':'jagobo_animated_oak','kind':'third_party','status':'VERIFIED',
            'author':receipt['author'],'source':receipt['source'],'license':receipt['license'],
            'evidence':[receipt['source_api'],receipt['license_url']], 'verified_on':receipt['verified_on'],
            'use':'Kermes oak adaptation: preserve source wind, create growth/fall/harvest derivatives; CC BY attribution required.',
            'files':files}
    old=[r for r in registry['assets'] if r['id']==record['id']]
    if old: assert old==[record]
    else: registry['assets'].append(record); registry_path.write_text(json.dumps(registry,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'verified_files':len(files),'input_sha256':{f['path']:f['sha256'] for f in files}},indent=2))
if __name__=='__main__': main()
