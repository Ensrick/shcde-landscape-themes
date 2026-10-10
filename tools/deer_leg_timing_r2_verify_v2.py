"""Hash-bound complete-cervid review verification, before any app replacement."""
from pathlib import Path
import sys,json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
helpers=sorted(ROOT.glob('tools/deer_leg_timing_r2_*.py'))
sources=[ROOT/p for p in ('assets_src/deer_demo_r1/DEER_DEMO.fbx','assets_src/deer_demo_r1/T_Deer.png','assets_src/deer_demo_r1/T_Antler.png','assets_src/animals_quaternius/Deer.fbx','assets_src/animals_quaternius/Stag.fbx')]
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in helpers+sources}})
base=ROOT/'work/deer_leg_timing_r2';out=base/'verification.json';assert not out.exists()
old=Path.home()/'Downloads/Byzantine Animal Review App';app=Path.home()/'Downloads/Byzantine Animal Review App Forelegs R2';detail=read(app/'foreleg_update_receipt.json');delivery=read(app/'app_receipt.json');oldreceipt=read(old/'app_receipt.json')
for folder,receipt in [(old,oldreceipt),(app,delivery)]:
 for rel,h in {**receipt['sourceMediaHashes'],**receipt['appHashes']}.items():assert sha(folder/rel)==h,(folder.name,rel)
new=read(app/'review_manifest.json');previous=read(old/'review_manifest.json');changed={(v['animal'],v['clip']) for v in detail['changes']};assert len(changed)==16
retained=[]
for c in new['clips']:
 if (c['animal'],c['clip']) not in changed:
  oldc=next(v for v in previous['clips'] if v['animal']==c['animal'] and v['clip']==c['clip']);assert c==oldc
  for field in ('video','poster','sheet'):
   if c.get(field):assert sha(app/c[field])==sha(old/c[field])
  retained.append({'animal':c['animal'],'clip':c['clip'],'video_sha256':c['sha256']})
assert len(retained)==58
expected={'deer':'7d8b93a41504c380275d321235f7b4cfc1398cfb910d14730859f6dcb0c2d60b','stag':'6162894c50e6d71f0eb2634bb5531f9a36888d7f773d26bef372022910c48d12'}
animals=[];views=0
for animal,h in expected.items():
 b=base/animal/'candidate_v3';build=read(b/'candidate_report.json');prep=read(b/'all_clips.json');audit=read(b/'saved_audit.json');render=read(b/'render_full/manifest.json')
 assert build['source_sha256']==sha(ROOT/build['source_scene'])==h
 assert build['candidate_sha256']==sha(ROOT/build['candidate_scene'])==prep['source_sha256']
 assert prep['scene_sha256']==sha(ROOT/prep['scene'])==audit['scene_sha256']==render['scene_sha256']
 assert audit['pass'] and not render['pilot'] and len(prep['clips'])==11
 for c in prep['clips']:
  if c['rest_preserved']:continue
  first,last=map(round,c['range'])
  for az in (45,225):
   rows=sorted([v for v in render['frames'] if v['clip']==c['clip'] and v['azimuth']==az],key=lambda v:v['frame']);assert [v['frame'] for v in rows]==list(range(first,last+1))
   for row in rows:assert sha(ROOT/row['image'])==row['sha256']==detail['rendered_input_sha256'][row['image']]
   views+=len(rows)
  v=next(v for v in new['clips'] if v['animal']==animal and v['clip']==c['clip']);assert v['native_samples']==last-first+1 and v['decoded_frames']==last-first+1+(30 if c['blood'] else 0)
 death=next(c for c in prep['clips'] if c['clip']=='Death');arrow=next(c for c in prep['clips'] if c['clip']=='ArrowDeath');assert death['action']==arrow['action'] and death['ground']==arrow['ground'] and death['blood'] and arrow['blood']
 animals.append({'animal':animal,'candidate_scene':prep['scene'],'candidate_sha256':prep['scene_sha256'],'preserved_original_actions':build['protected_action_count'],'maximum_ankle_reach_projection_m':max(v['donor_target_projection_m'] for a in build['actions'] for f in a['solve_checks'] for v in f['sides'].values()),'saved_checks':audit['comparisons'],'saved_measurements':audit['reports'],'receipt_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in (b/'candidate_report.json',b/'all_clips.json',b/'saved_audit.json',b/'render_full/manifest.json')}})
approval=read(ROOT/'art/animals/deer_rest_r1/AUTHOR_APPROVAL_2026-10-09.json');preserved=[]
for row in approval['approved_scenes']+approval['approved_gifs']:
 p=Path.home()/row['path'] if row['path'].startswith('Downloads/') else ROOT/row['path'];assert sha(p)==row['sha256'];preserved.append(row)
r3=Path.home()/'Downloads/Byzantine Deer Foreleg Review R3';r3receipt=read(r3/'review_receipt.json')
for row in r3receipt['clips']:assert sha(r3/row['video'])==row['sha256']
approved={'author_words':'Good, keep going and fix the same issue in the rest of the deer and stag animations, then update the review app so I can see them all.','scope':'Previously shown R3 adult deer Idle/Walk accepted; extension authorized. New R2 clips and game integration require review.','shown_review_receipt_sha256':sha(r3/'review_receipt.json'),'shown_videos':r3receipt['clips']}
result={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'issue':'L-28-LEG','state':'OPEN; full adult deer/stag review delivered; author verification pending','provenance':gate,'animals':animals,'changed_clips':16,'retained_clips':retained,'approved_rest_inputs_preserved':preserved,'previous_r3_author_approval':approved,'candidate_frame_views':views,'all_app_clips':74,'old_app_preserved_verified':True,'new_app_receipt_sha256':sha(app/'app_receipt.json'),'package_receipt_sha256':sha(app/'foreleg_update_receipt.json'),'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in helpers+sources},'limits':'Same-action angular and skin-stretch regression; absolute native-length, unit-scale and floor checks. Original localized folded/hindquarter skin risks remain. Numerical checks are not anatomical or author certification.','game_changes':False}
out.write_bytes((json.dumps(result,indent=2)+'\n').encode());print('CERVID_VERIFY_PASS',views,'frame/views,16 updated clips,58 retained clips,74 app clips',flush=True)
