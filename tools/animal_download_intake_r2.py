"""Verify exact download UIDs/licences and register preserved sources before import.

Boar's contradictory personal-use notice is inventoried but not imported.
This writes only additive owned registry/credit sections, never source replacements.
"""
from pathlib import Path
import hashlib, io, json, re, urllib.request, zipfile
ROOT=Path(__file__).resolve().parents[1]
DOWNLOADS=Path.home()/'Downloads'
OUT=ROOT/'art/animals/downloads_r2'
OUT.mkdir(parents=True,exist_ok=True)
SPECS=[
 ('deer_demo_wildmesh_r1','deer-realistic-3d-model-demo-free.zip','3997d669818c4e0d8c8bcafb0a1ae2ee','WildMesh_3D','by-nc','deer_demo_r1'),
 ('bear_wildmesh_r1','realistic-animated-bear-3d-model.zip','bffc3c87d2d148ff8533e1cc8a11c9f1','WildMesh_3D','by','bear_wildmesh_r1'),
 ('boar_animalmesh_pending_r1','animated-realistic-boar-3d-animal-model.zip','f672a7fd93e84997b80a54ba30956111','AnimalMesh3D','by',None)]
def sha(b):return hashlib.sha256(b).hexdigest()
registry=ROOT/'docs/assets/landscape_assets.json'
records=[]
for identity,name,uid,creator,slug,dest in SPECS:
 path=DOWNLOADS/name;raw=path.read_bytes()
 zone=Path(str(path)+':Zone.Identifier').read_text(encoding='utf-8')
 assert '/archives/'+uid+'/source/' in zone,'Archive identity mismatch'
 api=json.load(urllib.request.urlopen('https://api.sketchfab.com/v3/models/'+uid,timeout=30))
 assert api['uid']==uid and api['user']['username']==creator and api['license']['slug']==slug
 outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None
 source=outer
 nested={}
 if 'source/source.zip' in outer.namelist():
  inner=outer.read('source/source.zip');source=zipfile.ZipFile(io.BytesIO(inner));assert source.testzip() is None
  nested={'member':'source/source.zip','sha256':sha(inner),'bytes':len(inner)}
 url='https://sketchfab.com/3d-models/'+uid
 files=[]
 for info in source.infolist():
  if not info.is_dir() and info.filename.lower().endswith(('.fbx','.png','.jpg')):
   data=source.read(info.filename)
   rec={'archive_member':info.filename,'sha256':sha(data),'bytes':len(data)}
   if dest:
    target=ROOT/'assets_src'/dest/Path(info.filename).name
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert target.read_bytes()==data,'Protected source differs'
    else:target.write_bytes(data)
    rec['path']=target.relative_to(ROOT).as_posix()
   files.append(rec)
 status='VERIFIED' if dest else 'UNVERIFIED'
 license='CC-BY-NC-4.0' if slug=='by-nc' else 'CC-BY-4.0'
 record={'id':identity,'status':status,'verified_on':'2026-10-08','name':api['name'],
  'author':api['user']['displayName'],'source':url,'source_uid':uid,'license':license,
  'license_evidence':api['license'],'description':api['description'],
  'api_animation_count':api['animationCount'],'archive':{'name':name,'bytes':len(raw),'sha256':sha(raw),
  'identity_evidence':'NTFS archive UID matches exact primary API; signed query discarded'},
  'nested_archive':nested,'files':files}
 if not dest:
  record['restriction']='API says CC BY4.0; description says personal use only. Record conflict; no import or redistribution until terms resolved.'
 else:
  text=registry.read_text(encoding='utf-8');r=json.loads(text)
  entry={'id':identity,'kind':'third_party','status':status,'author':record['author'],'source':url,'license':license,
   'evidence':['https://api.sketchfab.com/v3/models/'+uid,'art/animals/downloads_r2/source_receipts.json'],
   'verified_on':'2026-10-08','use':'Offline noncommercial fitting and source animation review; attribution required',
   'files':[{k:f[k] for k in ('path','sha256','bytes')} for f in files]}
  old=next((a for a in r['assets'] if a['id']==identity),None)
  if old:assert old==entry,'Do not rewrite existing provenance'
  else:
   marker='  "assets": [\n';assert text.count(marker)==1
   registry.write_bytes(text.replace(marker,marker+'    '+json.dumps(entry,indent=2).replace('\n','\n    ')+',\n',1).encode())
  credits=ROOT/'CREDITS.md';heading='## '+record['name']+' intake (2026-10-08)'
  if heading not in credits.read_text(encoding='utf-8'):
   section='\n'+heading+'\n\n'+record['name']+' by '+record['author']+', [original]('+url+'),\n['+license+']('+api['license']['url']+').\nPreserved model, maps and source rig; local fitting will adapt Quaternius motion.\nCredit required; deer demo is noncommercial only. Exact licence, archive and file\nhashes: art/animals/downloads_r2/source_receipts.json. No public source upload.\n'
   with credits.open('ab') as f:f.write(section.encode())
 records.append(record)
(OUT/'source_receipts.json').write_bytes((json.dumps({'status':'INTAKE; not installed or approved','assets':records},indent=2)+'\n').encode())
print(json.dumps([{'id':r['id'],'status':r['status'],'files':len(r['files']),'api_clips':r['api_animation_count']} for r in records]))
