"""Saved-output regression and preservation gate; does not alter any animal/media."""
from pathlib import Path
import sys,json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
helpers=sorted(ROOT.glob('tools/deer_leg_timing_r1_*.py'))
art=[ROOT/p for p in ('assets_src/deer_demo_r1/DEER_DEMO.fbx','assets_src/deer_demo_r1/T_Deer.png','assets_src/deer_demo_r1/T_Antler.png','assets_src/animals_quaternius/Deer.fbx','assets_src/animals_quaternius/Stag.fbx')]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in helpers+art}})
base=ROOT/'work/deer_leg_timing_r1';out=base/'verification_r3.json';assert not out.exists()
auditpath=base/'saved_audit_v5.json';audit=read(auditpath);buildpath=base/'candidate_v3/candidate_report.json';build=read(buildpath);renderpath=base/'candidate_v3/render_complete/manifest.json';render=read(renderpath);preview=Path.home()/'Downloads/Byzantine Deer Foreleg Review R3';packagepath=preview/'review_receipt.json';package=read(packagepath)
assert build['source_sha256']==sha(ROOT/build['source_scene'])=='9d64c364b3ed46349d4293be2ead59af7f67db78b40a5455a549db60fdfc7787'
assert build['candidate_sha256']==sha(ROOT/build['candidate_scene'])==render['scene_sha256']
assert package['candidate_manifest_sha256']==sha(renderpath)
assert sha(preview/'index.html')==package['page_sha256']
def defects(report):
 failures=[]
 if report['minimum_skin_height_m']<-.001:failures.append('skin below floor')
 if report['edge_stretch_p95']>=1.5:failures.append('widespread skin stretch')
 if report['foreleg_edge_stretch_max']>=2:failures.append('local foreleg stretch')
 if report['unit_scale_error']>=.001:failures.append('bone scale changed')
 if max(report['max_world_rotation_step_deg_per_eighth_frame'].values())>2.5:failures.append('rapid foreleg/hoof turn')
 # Action-specific regression ceiling: comparable to this actual donor trajectory.
 cap=1.1 if report['clip']=='Idle' else 2.0
 if min(report['speeds'][side+'Ankle']['max_down'] for side in ('L','R')) < -cap:failures.append('rapid hoof return')
 return failures
results=[]
for clip in ('Idle','Walk'):
 before=next(r for r in audit['reports'] if r['version']=='before' and r['clip']==clip);after=next(r for r in audit['reports'] if r['version']=='candidate' and r['clip']==clip)
 assert before['scene_sha256']==build['source_sha256'] and after['scene_sha256']==build['candidate_sha256']
 red=defects(before);green=defects(after);assert red and not green,(clip,red,green)
 # Negative fixture operates only on the report validator, not on a native rig.
 mutant={**after,'speeds':{**after['speeds'],'LAnkle':{**after['speeds']['LAnkle'],'max_down':-8}}};assert 'rapid hoof return' in defects(mutant)
 for az in (45,225):
  rows=sorted([r for r in render['frames'] if r['clip']==clip and r['azimuth']==az],key=lambda r:r['frame']);expected=101 if clip=='Idle' else 36;assert [r['frame'] for r in rows]==list(range(1,expected+1))
  for row in rows:assert sha(ROOT/row['image'])==row['sha256']
 result={'clip':clip,'baseline':'RED','baseline_failures':red,'candidate_numeric':'PASS','author_verdict':'PENDING','before':before,'candidate':after};results.append(result)
 print('FORELEG_REGRESSION',clip,'baseline',red,'candidate PASS',flush=True)
preserved=[]
approvalpath=ROOT/'art/animals/deer_rest_r1/AUTHOR_APPROVAL_2026-10-09.json';approval=read(approvalpath)
for row in approval['approved_scenes']+approval['approved_gifs']:
 p=Path.home()/row['path'] if row['path'].startswith('Downloads/') else ROOT/row['path'];assert sha(p)==row['sha256'];preserved.append({'path':row['path'],'sha256':row['sha256'],'unchanged':True})
oldapp=Path.home()/'Downloads/Byzantine Animal Review App';oldreceipt=read(oldapp/'app_receipt.json')
for path,digest in {**oldreceipt['appHashes'],**oldreceipt['sourceMediaHashes']}.items():assert sha(oldapp/path)==digest,('old app/media changed',path)
for row in package['clips']:
 assert sha(preview/row['video'])==row['sha256']
 assert row['frames']==(101 if row['clip']=='Idle' else 36) and row['fps']==30
payload={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'issue':'L-28-LEG','state':'OPEN; corrected idle/walk candidate, author review and broader coverage pending','provenance':gate,'candidate_scene':build['candidate_scene'],'candidate_sha256':build['candidate_sha256'],'preserved_original_action_count':build['protected_action_count'],'preserved_mesh_rest_signature':build['protected_mesh_rest_signature'],'results':results,'approved_rest_sources_unchanged':preserved,'old_app_files_and_media_verified':len(oldreceipt['appHashes'])+len(oldreceipt['sourceMediaHashes']),'raw_candidate_frame_views':len(render['frames']),'videos':package['clips'],'receipt_hashes':{p.relative_to(ROOT).as_posix():sha(p) for p in [buildpath,auditpath,renderpath,ROOT/'work/deer_leg_timing_r1/package_receipt.json']},'package_receipt_sha256':sha(packagepath),'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in helpers+art},'scope':'adult deer Idle/Walk only; no installation, author acceptance, stag/fawn or other clip correction','self_review':'Astra (ChatGPT Codex); no independent reviewer','regression_limits':'2.5 degree shortest world arc per eighth-frame and 1.1/2.0 m/s downward Idle/Walk caps are specific continuity tripwires, not universal anatomical bounds; actual baseline and saved candidate compared','negative_fixture':'validator report only; does not prove a mutated real-rig pipeline'}
out.write_bytes((json.dumps(payload,indent=2)+'\n').encode());print('FORELEG_PRESERVATION',len(preserved),'approved source/media checks; old app',payload['old_app_files_and_media_verified'],'files unchanged',flush=True)
