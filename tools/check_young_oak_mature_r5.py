"""Isolate mature oak from pruned neighbours to verify unchanged rendered art."""
from pathlib import Path
import json,hashlib,sys
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
OUT=ROOT/'work/kermes_oak_young_r5'
check(json.loads((OUT/'manifest.json').read_text(encoding='utf-8')))
recipe=ROOT/'tools/render_oak_wind_r4.py'
original=recipe.read_text(encoding='utf-8').split('same=lambda x:')[0]
needle="o.hide_render=not(typ==mode or (mode not in ('standing','withered') and typ=='stump'))"
assert original.count(needle)==1
original=original.replace(needle,"o.hide_render=o['growth_stage']!='mature' or not(typ==mode or (mode not in ('standing','withered') and typ=='stump'))")
results={}
for label,folder in [('R4','work/kermes_oak_wind_r4'),('R5','work/kermes_oak_young_r5')]:
    namespace={'__file__':str(Path(__file__))}
    sys.argv=[str(Path(__file__))]
    exec(compile(original.replace('work/kermes_oak_wind_r4',folder),str(recipe),'exec'),namespace)
    for az in (45,135,225,315):
        for pose in range(1,26):
            namespace['render'](f'isolated_a{az}_{pose:02d}.png',az,{s:'standing' for s in namespace['stages']},{s:pose for s in namespace['stages']})
    results[label]={'scene_sha256':namespace['manifest']['scene_sha256'],
                    'raw_directory':namespace['RAW'].relative_to(ROOT).as_posix(),
                    'frames':namespace['metadata']}
result={'recipe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'baseline_render_recipe_sha256':hashlib.sha256(recipe.read_bytes()).hexdigest(),
        'scope':'Only mature visible; same original camera/light/native scale; remove cross-stage indirect illumination',
        'renders':results}
(OUT/'mature_isolation_metadata.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('MATURE_ISOLATION_RENDERED',200,flush=True)
