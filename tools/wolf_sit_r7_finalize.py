"""Freeze exact review coverage, recipe/source/candidate/output hashes; no acceptance."""
from pathlib import Path
import sys,json,hashlib,argparse
from PIL import Image,ImageSequence
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--scene',required=True);p.add_argument('--review',required=True);a=p.parse_args();base=ROOT/a.scene;review=Path(a.review);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
helpers=sorted((ROOT/'tools').glob('wolf_sit_r[1-7]_*.py'));inputs={p.relative_to(ROOT).as_posix():sha(p) for p in helpers};gate=check({'input_sha256':inputs})
prep=json.loads((base/'prepare.json').read_text(encoding='utf-8'));audit=json.loads((base/'audit.json').read_text(encoding='utf-8'));full=json.loads((base/'full/manifest.json').read_text(encoding='utf-8'));pilot=json.loads((base/'pilot/manifest.json').read_text(encoding='utf-8'));package=json.loads((base/'full_package.json').read_text(encoding='utf-8'))
assert sha(ROOT/prep['source_scene'])==prep['source_sha256'];assert sha(ROOT/prep['scene'])==prep['scene_sha256']==full['scene_sha256']==pilot['scene_sha256']==package['scene_sha256'];assert audit['status']=='PASS_SAMPLED' and audit['seated_front_paw_support_pass'];assert len(prep['original_actions'])==177
coverage=[]
for c in prep['actions']:
 name=c['clip'];expected=c['frames'];rows=[r for r in full['frames'] if r['clip']==name];assert len(rows)==expected*2
 for az in (45,225):
  frames=[r for r in rows if r['azimuth']==az];assert [r['phase'] for r in frames]==list(range(expected));assert [r['frame'] for r in frames]==list(range(1,expected+1))
 for r in rows:assert sha(ROOT/r['image'])==r['sha256']
 pp=[r for r in pilot['frames'] if r['clip']==name];assert len(pp)==20
 for az in (45,135,225,315):assert len([r for r in pp if r['azimuth']==az])==5
 for r in pp:assert sha(ROOT/r['image'])==r['sha256']
 checks=[r for r in audit['rows'] if r['clip']==name];assert len(checks)==(expected-1)*4+1
 coverage.append({'clip':name,'full_source_frames':expected,'full_views':2,'pilot_views':4,'quarter_frame_samples':len(checks),'min_floor_m':min(r['min_z'] for r in checks),'maximum_edge95':max(r['p95_edge_stretch'] for r in checks),'maximum_bone_scale_error':max(r['bone_scale_error'] for r in checks),'seated_front_paw_min_z_max_m':max(max(r['paw_skin_min_z']['LegFLAnkle'],r['paw_skin_min_z']['LegFRAnkle']) for r in checks) if name=='SittingIdle' else None})
for o in package['outputs']:
 path=review/o['file'];assert sha(path)==o['sha256']
 if path.suffix=='.gif':
  with Image.open(path) as im:count=im.n_frames;total=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(im))
  assert count==o['frames'] and total==o['duration_ms']
evidence=[base/'prepare.json',base/'audit.json',base/'landmarks.json',base/'pilot/manifest.json',base/'full/manifest.json',base/'full_package.json',ROOT/'work/wolf_sit_r1/prepare.json',ROOT/'work/wolf_sit_r1/audit.json',ROOT/'work/wolf_sit_r1/landmarks.json',ROOT/'work/wolf_sit_r1/pilot/manifest.json',ROOT/'work/wolf_sit_r2/prepare.json',ROOT/'work/wolf_sit_r2/audit.json',ROOT/'work/wolf_sit_r2/landmarks.json',ROOT/'work/wolf_sit_r2/pilot/manifest.json',ROOT/'work/wolf_sit_r3/prepare.json',ROOT/'work/wolf_sit_r3/audit.json',ROOT/'work/wolf_sit_r3/landmarks.json',ROOT/'work/wolf_sit_r3/pilot/manifest.json',ROOT/'work/wolf_sit_r4/prepare.json',ROOT/'work/wolf_sit_r4/audit.json',ROOT/'work/wolf_sit_r4/landmarks.json',ROOT/'work/wolf_sit_r4/pilot/manifest.json',ROOT/'work/wolf_sit_r5_probe/prepare.json',ROOT/'work/wolf_sit_r5_probe/pilot/manifest.json']
continuity=json.loads((base/'continuity.json').read_text(encoding='utf-8'));assert continuity['status']=='PASS_SAMPLED_SLOW_MOTION_CONTINUITY';evidence.extend([base/'continuity.json',ROOT/'work/wolf_sit_r6/continuity.json'])
receipt={'continuity':continuity,'state':'PROPOSED offline full-action art review; not exported/installed/accepted','source_scene':prep['source_scene'],'source_sha256':prep['source_sha256'],'candidate':prep['scene'],'candidate_sha256':prep['scene_sha256'],'preserved_original_actions':len(prep['original_actions']),'protected_geometry':prep['protected_geometry'],'canine_idle_overlay':prep['canine_idle_overlay'],'cached_baseline_metadata_sha256':prep['cached_baseline_metadata_sha256'],'coverage':coverage,'joins_vertex_max_m':audit['joins_vertex_max_m'],'provenance':gate,'recipes_sha256':inputs,'evidence_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in evidence},'review_outputs':package['outputs'],'limitations':['Cross-species donor adapted with canine support targets; author anatomy and complete motion approval pending','No complete self-collision or clinical ROM certification','Exact native sitting requests/cadence/alternate/shadow mapping and live acceptance pending','WildMesh wolf CC BY-NC4.0 distribution restriction retained']}
doc=ROOT/'art/animals/wolf_sit_r1';doc.mkdir(parents=True,exist_ok=True);(doc/'REVIEW_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');(review/'review_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('WOLF_SIT_FROZEN',json.dumps(coverage))
