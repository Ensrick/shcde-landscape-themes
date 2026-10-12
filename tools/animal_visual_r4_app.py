# Publish the complete R4 sprite reviewer and preserve the existing 3D review app.
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,re,shutil
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--review',type=Path,required=True);p.add_argument('--host',type=Path);a=p.parse_args();a.review=a.review.resolve()
 receipt=a.review/'review.json';m=json.loads(receipt.read_bytes());assert m['full'] and len(m['rows'])==m['finished_frames']==4504
 groups={};images=set()
 for row in m['rows']:
  assert re.fullmatch(r'[A-Za-z0-9_-]+\.png',row['image']),row['image']
  path=a.review/'assets'/row['image'];assert sha(path)==row['finished_sha256'];assert row['body_alpha_exact']
  assert row['image'] not in images;images.add(row['image']);key=(row['species'],row['clip'],row['phases'])
  groups.setdefault(key,{}).setdefault(row['facing'],[]).append(row)
 clips=[]
 for key,dirs in groups.items():
  assert set(dirs)==set(range(8));facings={}
  for facing,rows in dirs.items():
   rows.sort(key=lambda v:v['phase']);assert [v['phase'] for v in rows]==list(range(key[2]));facings[str(facing)]=[v['image'] for v in rows]
  clips.append({'id':'/'.join(map(str,key)),'species':key[0],'clip':key[1],'phases':key[2],'facings':facings})
 assert len(clips)==46
 data={'manifest_sha256':sha(receipt),'frames':len(images),'animals':['deer','stag','fawn','wolf','bear'],'clips':clips}
 template=ROOT/'art/animals/visual_r4/review_template.html';html=template.read_text(encoding='utf-8');assert html.count('%%DATA%%')==1;html=html.replace('%%DATA%%',json.dumps(data,separators=(',',':')))
 old=a.review/'index.html';stamp=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ');backup=a.review/('index.before-app-'+stamp+'.html');shutil.copy2(old,backup);assert sha(old)==sha(backup)
 old.write_text(html,encoding='utf-8',newline='\n')
 report={'state':'PROPOSED; not installed','frames':4504,'clips':46,'direction_loops':368,'review_manifest_sha256':sha(receipt),'template_sha256':sha(template),'publisher_sha256':sha(Path(__file__)),'index_sha256':sha(old),'full_media_hashes_verified':len(images),'previous_index_backup':backup.name,'review_notes_namespace':'separate from3D approvals, bound to finished manifest SHA'}
 if a.host:
  host=a.host.resolve();index=host/'index.html';before=index.read_bytes();assert b'id="animalTabs"' in before
  preserved={str(v.relative_to(host)).replace('\\','/'):sha(v) for v in host.rglob('*') if v.is_file() and v!=index}
  backup=host/('index.before-sprites-r4-'+stamp+'.html');backup.write_bytes(before);assert sha(backup)==sha(index)
  relative='../'+a.review.name.replace(' ','%20')+'/index.html'
  html=before.decode('utf-8');assert 'id="spriteModeBar"' not in html,'host already upgraded; inspect instead of duplicate insertion'
  html=re.sub(r'<h1>Wildlife review.*?</h1>','<h1 id="reviewModeTitle">Wildlife review · corrected sprites R4</h1>',html,count=1)
  html=html.replace('class="header-actions"','class="header-actions" id="sourceHeaderActions"',1)
  controls='''<div id="spriteModeBar" style="padding:12px 24px;display:flex;gap:12px"><button onclick="setAnimalReviewMode(true)">Corrected game sprites</button><button onclick="setAnimalReviewMode(false)">Approved 3D source previews</button></div><section id="spriteReviewPane" style="padding:0 20px"><iframe id="spriteReviewFrame" title="All corrected animal sprite animations" src="'''+relative+'''" style="width:100%;height:1200px;border:0;background:#202620"></iframe></section>'''
  html=html.replace('<nav id="animalTabs"',controls+'\n<nav id="animalTabs"',1)
  script='''<script>function setAnimalReviewMode(sprites){document.getElementById('spriteReviewPane').hidden=!sprites;document.getElementById('animalTabs').style.display=sprites?'none':'';document.querySelector('main.workspace').style.display=sprites?'none':'';document.getElementById('sourceHeaderActions').style.display=sprites?'none':'';document.getElementById('reviewModeTitle').textContent=sprites?'Wildlife review · corrected sprites R4':'Wildlife review · approved 3D sources';if(sprites)document.getElementById('player').pause();}window.addEventListener('DOMContentLoaded',()=>setAnimalReviewMode(true));</script>'''
  html=html.replace('</body>',script+'\n</body>',1);index.write_text(html,encoding='utf-8',newline='\n')
  assert all(sha(host/rel)==digest for rel,digest in preserved.items()),'protected old app/media changed'
  report.update({'host_index_sha256':sha(index),'host_backup':backup.name,'protected_old_files':preserved,'protected_old_files_verified':len(preserved)})
 (a.review/'app_update_receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print('ANIMAL_R4_APP_OK4504 frames46 actions368 loops',a.host or a.review)

if __name__=='__main__':main()
