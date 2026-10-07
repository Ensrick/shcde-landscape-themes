"""Append own credit/registry entry without regenerating shared ledgers."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];MAIN=ROOT.parent/'shcde-byzantine-mod'
credit='''
## Landscape Kermes-oak candidate - Jagobo

| Source | Creator | Licence | Use |
|---|---|---|---|
| Animated Oak Trees | Jagobo | CC BY4.0; https://creativecommons.org/licenses/by/4.0/ | Stylized Kermes-oak candidate; https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e |

Our changes to Jagobo's Animated Oak Trees:
- Selected the upright tree, compacted the crown, adjusted leaf material, sampled
  the source wind excursion and made four growth stages, cuts, falls and harvest
  states for isometric sprites. Original generic oak leaf silhouettes retained.
- Primary Sketchfab API licence verified2026-10-07. Source and archive hashes:
  companion docs/assets/animated_oak_intake_2026-10-07.json and landscape_assets.json.
'''
p=MAIN/'CREDITS.md';s=p.read_text(encoding='utf-8')
if '## Landscape Kermes-oak candidate - Jagobo' not in s:p.write_text(s+credit,encoding='utf-8',newline='\n')
entry={'title':'Animated Oak Trees (Kermes-oak landscape candidate)','licence':'CC BY4.0','status':'verified','prepared':[],
       'creditsRows':[['Animated Oak Trees','Jagobo','CC BY4.0']], 'changes':"Our changes to Jagobo's Animated Oak Trees:",
       'note':'Primary Sketchfab API and CC BY4.0 verified2026-10-07; source https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e. All6 original file hashes in companion landscape registry. Attribution and modifications supplied with rendered candidate. Generic donor leaf silhouettes retained; no source-model archive in package.'}
p=MAIN/'tools/release/third_party_models.json';s=p.read_text(encoding='utf-8');parsed=json.loads(s)
if 'landscape_jagobo_animated_oak' not in parsed['models']:
    marker='"models": {';assert s.count(marker)==1
    s=s.replace(marker,marker+'\n    "landscape_jagobo_animated_oak": '+json.dumps(entry,indent=2).replace('\n','\n    ')+',',1)
    json.loads(s);p.write_text(s,encoding='utf-8',newline='\n')
print('OAK_CREDITS_RECORDED')
