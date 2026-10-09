"""Freeze complete animal review evidence; do not promote export/live acceptance."""
from pathlib import Path
import json, hashlib, sys, html
from PIL import Image, ImageSequence
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=ROOT/'work/animal_native_actions_r2'
reviews=Path.home()/'Downloads/Byzantine Animal Actions R2'
recipes=sorted((ROOT/'tools').glob('animal_native_actions_r*.py'))
assets=sum([list((ROOT/('assets_src/'+name)).iterdir()) for name in ('bear_wildmesh_r1','boar_personal_review_r1','pig_quaternius_r1')],[])
gate=check({'input_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in recipes+assets}})
prep={name:json.loads((base/(name+'_prepare.json')).read_text()) for name in ('bear','boar')}
donor=json.loads((base/'boar_death_probe_r3/prepare.json').read_text())
original_probe=json.loads((base/'boar_death_probe/prepare.json').read_text())
assert original_probe['scene_sha256']==donor['scene_sha256'],'Mode-preserving successor must be compared honestly'
assert set(donor['rotation_modes_preserved'].values())=={'QUATERNION'}
audits=[base/'bear_complete_reopened_audit_r6.json',base/'boar_reopened_audit_r4.json',base/'boar_death_r3_reopened_audit_r6.json']
audit_records=[json.loads(p.read_text()) for p in audits]
assert all(r['status'].startswith('PASS reopened') for r in audit_records)
for p in list(prep.values())+[donor]:assert sha(ROOT/p['scene'])==p['scene_sha256']
approved=json.loads((ROOT/'art/animals/bear_boar_r1/REVIEW_RECEIPT.json').read_text())
protected=[{'path':a['scene'],'sha256':a['scene_sha256']} for a in approved['preparation']['animals']]
protected.extend([{'path':'work/wolf_rest_r16/wolf_rest_r16.blend','sha256':'623b1a9aa7636a1f083b2a66576e0cc062ae36036fcd881d85b854c2174095bc'},
 {'path':'work/deer_rest_r4/deer_rest_r4.blend','sha256':'87778d4c7bf17b226514ed2e8fab1b3587cf178c59dfde2ccaac366d3845090a'},
 {'path':'work/stag_rest_r4/stag_rest_r4.blend','sha256':'2737b91732fa300cd9cd69afcfe27d1fdc5eff00c74764b28dc75ac38a40d34c'}])
for p in protected:assert sha(ROOT/p['path'])==p['sha256'],('Approved scene changed',p)
entries=[];pixel_checks=0;complete=set()
for folder in ('bear_locomotion','bear_secondary','boar_locomotion','boar_secondary','boar_death_probe'):
    review_path=reviews/folder/'review_manifest.json';r=json.loads(review_path.read_text());m_path=ROOT/r['source_manifest'];m=json.loads(m_path.read_text())
    assert sha(m_path)==r['inputs_sha256'][r['source_manifest']]
    proposed=donor if folder=='boar_death_probe' else prep[m['animal']]
    assert proposed['scene_sha256']==m['scene_sha256']
    assert not m['pilot']
    for clip in dict.fromkeys(row['clip'] for row in m['frames']):
        source=next(x for x in proposed['clips'] if x['clip']==clip)
        expected=list(range(source['first'],source['last']+1,m['source_frame_step']))
        if expected[-1]!=source['last']:expected.append(source['last'])
        for view in (45,225):assert [x['frame'] for x in m['frames'] if x['clip']==clip and x['azimuth']==view]==expected
        complete.add((m['animal'],clip,'donor' if folder=='boar_death_probe' else 'native'))
    for name,digest in r['inputs_sha256'].items():
        path=ROOT/name;assert sha(path)==digest
        if path.suffix=='.png':
            with Image.open(path) as im:
                assert im.mode=='RGBA' and im.size==(384,384);box=im.getchannel('A').getbbox()
                assert box and min(box[:2])>=1 and max(box[2:])<=383,('Pixel crop',name,box)
            pixel_checks+=1
    for v in r['outputs']:
        for key in ('gif','board'):assert sha(reviews/folder/v[key])==v[key+'_sha256']
        with Image.open(reviews/folder/v['gif']) as im:
            assert im.n_frames==v['decoded_frames'];assert sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))==v['decoded_ms']
    entries.append({'folder':folder,'review_manifest_sha256':sha(review_path),'source_manifest':r['source_manifest'],'source_manifest_sha256':sha(m_path),'scene_sha256':m['scene_sha256'],'frames':len(m['frames']),'outputs':r['outputs']})
expected={(animal,x['clip'],'native') for animal,p in prep.items() for x in p['clips']}|{('boar','DeathSource','donor')}
assert complete==expected
assert {x['clip'] for x in audit_records[0]['actions']}=={x['clip'] for x in prep['bear']['clips']}
assert {x['clip'] for x in audit_records[1]['actions']}=={x['clip'] for x in prep['boar']['clips']}
assert audit_records[2]['candidate_type'].startswith('full-body donor')
failures=[]
for filename in ('bear_locomotion.log','bear_secondary_r3.log','camera_red_green.log'):
    path=base/filename;assert path.exists();failures.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
partial=[]
for folder in ('render_bear_locomotion_full','render_bear_r3_secondary_full'):
    bank=base/folder;assert not (bank/'manifest.json').exists()
    records=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(bank.glob('*.png'))]
    inventory=base/(folder+'_retained_inventory.json');assert not inventory.exists();inventory.write_bytes((json.dumps(records,indent=2)+'\n').encode())
    partial.append({'folder':bank.relative_to(ROOT).as_posix(),'partial_frames':len(records),'inventory':inventory.relative_to(ROOT).as_posix(),'inventory_sha256':sha(inventory),'status':'FAILED crop; incomplete bank, not delivered as complete'})
receipt={'date':'2026-10-09','status':'PROPOSED complete offline native action batch; author approval PENDING; no export/runtime/install/live acceptance',
 'scope':'19 intact native clips (12 bear,7 boar) plus1 complete full-body Pig Death boar donor candidate. No wolf juveniles or corpse-removal action/mechanic.',
 'provenance':gate,'recipes_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in recipes},'approved_scenes_unchanged':protected,
 'native_preparation':prep,'boar_donor_preparation':donor,'original_donor_probe_hash_equivalence':'R2 and mode-preserving R3 scenes byte-identical; all original target modes were already quaternion. R3 adds a preservation guard, not a claim of an observed R2 defect.',
 'reopened_checks':audit_records,'review_storage':'Downloads/Byzantine Animal Actions R2','review_batches':entries,'full_native_render_frames':sum(x['frames'] for x in entries if x['folder']!='boar_death_probe'),'full_donor_render_frames':68,'raw_rgba_frames_hashed_and_pixel_crop_checked':pixel_checks,
 'retained_failures':failures,'retained_partial_banks':partial,'camera_regression':json.loads((base/'camera_red_green_r3.json').read_text()),
 'boar_release':'BLOCKED personal-use-only page/CC-BY metadata conflict remains. No public assets shipped.',
 'review_method':'Complete two-angle GIFs plus inspected five-phase sheets, decoded frame/duration and raw-pixel hashes. Native cadence, eight-facings coverage, all fractional contacts, loop seams, anatomy and author verdict are separate gates.',
 'next_gaps':['Boar attack/behavior and carrier decision','Deer/stag arrow deaths','Wolf native upright-sitting coverage','Native gazelle fawn/sex routing and art','Exact carrier/state/facing/alternate/shadow mapping, approved sprite export and author live QA']}
target=ROOT/'art/animals/native_actions_r2/REVIEW_RECEIPT.json';assert not target.exists();target.write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
page='<!doctype html><meta charset="utf-8"><title>Animal animation review</title><style>body{font:20px Arial;background:#5c634d;color:white}a{color:#fcdf9a}li{margin:1em}</style><h1>Animal animation review R2</h1><p>19 supplied native clips and a separate full-body boar death donor candidate. Proposed; not installed. Approved rests unchanged. Boar is personal preview only.</p><ul>'
for row in entries:page+=f'<li><a href="{row["folder"]}/index.html">{html.escape(row["folder"].replace("_"," ").title())}</a> ({len(row["outputs"])} actions)</li>'
page+='</ul><p>No wolf juveniles or corpse-removal work. Full action review and native mapping still pending.</p>'
(reviews/'index.html').write_bytes(page.encode())
print('COMPLETE_NATIVE_REVIEW_BATCH',len(complete),pixel_checks,sum(x['rendered_view_samples_checked'] for a in audit_records for x in a['actions']),flush=True)
