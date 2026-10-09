"""Freeze actual completed animal review evidence; never infer author acceptance."""
from pathlib import Path
import json,hashlib,sys,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=ROOT/'work/animal_death_effects_r1';art=ROOT/'art/animals/death_effects_r1'
prep=json.loads((base/'prepare.json').read_text(encoding='utf-8'));package=json.loads((base/'package_receipt.json').read_text(encoding='utf-8'));recipes={p.relative_to(ROOT).as_posix():sha(p) for p in sorted((ROOT/'tools').glob('animal_death_effects_r1_*.py'))};recipes['tools/check_animal_death_effects_commit_r1.py']=sha(ROOT/'tools/check_animal_death_effects_commit_r1.py')
assets={p:sha(ROOT/p) for p in prep['provenance']['checked_art_inputs'] if p.startswith('assets_src/')};gate=check({'input_sha256':{**recipes,**assets}})
evidence={};summary=[];total=0
for rec in prep['animals']:
 animal=rec['animal'];assert sha(ROOT/rec['scene'])==rec['scene_sha256'];assert sha(ROOT/rec['source_scene'])==rec['source_sha256']
 for kind in ('pilot','full'):
  path=base/f'render_{animal}_{kind}/manifest.json';m=json.loads(path.read_text(encoding='utf-8'));evidence[path.relative_to(ROOT).as_posix()]=sha(path)
  assert m['scene_sha256']==rec['scene_sha256'] and m['original_geometry_actions_reopened_unchanged'] and m['body_motion_identical_both_routes']
  expect=sorted(set(first+(rec['last']-first)*u for first in [rec['first']] for u in (0,.25,.5,.75,1))) if kind=='pilot' else list(range(rec['first'],rec['last']+1,m['source_frame_step']))
  if expect[-1]!=rec['last']:expect.append(rec['last'])
  for clip in ('Death','ArrowDeath'):
   for az in ((45,135,225,315) if kind=='pilot' else (45,225)):
    rows=[r for r in m['frames'] if r['clip']==clip and r['azimuth']==az];assert [r['frame'] for r in rows]==expect,(animal,kind,clip,az,'coverage')
    for r in rows:
     p=ROOT/r['image'];evidence[r['image']]=sha(p)
     with Image.open(p) as im:
      assert im.size==(384,384) and im.mode=='RGBA';box=im.getchannel('A').getbbox();assert box and min(box[:2])>0 and max(box[2:])<384,(r['image'],'alpha crop')
    total+=len(rows)
  assert len(m['floor_quarter_frame_checks'])==(rec['last']-rec['first'])*4+1
  assert min(min(r[k] for k in ('body_min_z','arrow_min_z','blood_min_z')) for r in m['floor_quarter_frame_checks'])>=-.0041
 summary.append({'animal':animal,'source_action':rec['body_action'],'same_action_both_routes':True,'source_first':rec['first'],'source_last':rec['last'],'fps':rec['fps'],'source_geometry_actions_reopened_unchanged':True,'quarter_frames_checked':(rec['last']-rec['first'])*4+1,'arrow_entry_distance_max_m':rec['arrow_entry_surface_distance_max'],'bear_tint':rec['bear_material_tint']})
for p in [base/'inventory.json',base/'prepare.json',base/'pilot_sheets/manifest.json',base/'pilot.log',base/'full.log']:evidence[p.relative_to(ROOT).as_posix()]=sha(p)
for p in (base/'pilot_sheets').glob('*.jpg'):evidence[p.relative_to(ROOT).as_posix()]=sha(p)
receipt={'date':'2026-10-09','status':'PROPOSED offline complete death/effect/material reviews; author verdict PENDING; no sprites/runtime/install/live acceptance','scope':'Identical ordinary/arrow body fall for wolf,deer,stag,bear,boar; blood on both routes; darker brown bear fur. Approved original rest scenes protected. No corpse-removal/pups.','provenance':gate,'source_assets_sha256':assets,'recipes_sha256':recipes,'preparation':prep,'summary':summary,'rendered_phase_view_samples':total,'evidence_sha256':evidence,'package':package,'limits':'Preservation/floor/crop checks do not prove anatomy, native mapping/cadence/shadows or author acceptance. Original source contact-bound failures remain. Boar personal preview only; public release BLOCKED.'}
target=art/'REVIEW_RECEIPT.json';assert not target.exists();target.write_bytes((json.dumps(receipt,indent=2)+'\n').encode());shutil.copyfile(base/'inventory.json',art/'INVENTORY.json');print('FINALIZED',total,'rendered phase/views; all five source scenes unchanged; author verdict pending')
