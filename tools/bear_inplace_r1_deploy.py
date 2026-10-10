"""Verify stage, preserve exact current app, atomically refresh owned files."""
from pathlib import Path
import json,hashlib,shutil,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}})
old=Path.home()/'Downloads/Byzantine Animal Review App';stage=Path.home()/'Downloads/Byzantine Animal Review App Bear Inplace R1';backup=Path.home()/'Downloads/Byzantine Animal Review App Before Bear Inplace R1';assert not backup.exists()
def verify(folder):
 r=json.loads((folder/'app_receipt.json').read_bytes())
 for p,h in {**r['sourceMediaHashes'],**r['appHashes']}.items():assert sha(folder/p)==h,(folder.name,p)
 assert sha(folder/'review_manifest.json')==r['sourceManifestSha256'];return r
before=verify(old);after=verify(stage);detail=json.loads((stage/'bear_inplace_update_receipt.json').read_bytes());assert sha(old/'app_receipt.json')==detail['previous_app_receipt_sha256']
a=json.loads((old/'review_manifest.json').read_bytes());b=json.loads((stage/'review_manifest.json').read_bytes());retained=[x for x in a['clips'] if (x['animal'],x['clip']) not in (('bear','Walk'),('bear','Run'))]
assert len(retained)==72 and all(x==next(y for y in b['clips'] if (y['animal'],y['clip'])==(x['animal'],x['clip'])) for x in retained)
shutil.copytree(old,backup);assert verify(backup)==before
changed=['review_manifest.json','data.js','index.html','app.js','app_receipt.json','bear_inplace_update_receipt.json']
for v in detail['changes']:changed.extend(v['after'][f] for f in ('video','poster','sheet'))
for rel in changed:
 source=stage/rel;dest=old/rel;dest.parent.mkdir(parents=True,exist_ok=True);temp=dest.with_name(dest.name+'.bear-r1-temp');assert not temp.exists();shutil.copyfile(source,temp);assert sha(temp)==sha(source);os.replace(temp,dest)
assert verify(old)==after
subprocess.run([sys.executable,str(ROOT/'art/animals/review_app_r2/validate.py'),str(old)],check=True)
record={'provenance':gate,'target':'Downloads/'+old.name,'stage':'Downloads/'+stage.name,'backup':'Downloads/'+backup.name,'old_receipt_sha256':sha(backup/'app_receipt.json'),'new_receipt_sha256':sha(old/'app_receipt.json'),'all_current_and_backup_hashes':'PASS','retained_clips':72,'changed_clips':2,'changed_files':changed,'game_files_changed':False,'desktop_used':False,'author_corrected_bear_verdict':'PENDING','instructions':'Refresh the already-open app; header Bear in-place R1; Bear > Run and Walk.'}
dest=ROOT/'work/bear_inplace_r1/app_deployment.json';assert not dest.exists();dest.write_bytes((json.dumps(record,indent=2)+'\n').encode());print('BEAR_INPLACE_APP_DEPLOYED')
