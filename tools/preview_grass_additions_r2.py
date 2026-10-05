"""R2 Oasis additions: slightly taller visible blades with the warmer palette."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/preview_grass_additions_r1.py'
code=source.read_text(encoding='utf-8')
for old,new in (
    ('work/grass_additions_r1','work/grass_additions_r2'),
    ('height=.07 if k==1 else .13','height=.09 if k==1 else .18'),
    ('scale=min(1.10,height/native_h)','scale=min(1.60,height/native_h)'),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
recipe_path=ROOT/'work/grass_additions_r2'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(recipe_path.read_text());recipe['source_hashes'][str(source.relative_to(ROOT))]=hashlib.sha256(source.read_bytes()).hexdigest()
recipe['blade_height_target_metres']=.18;recipe['low_clump_height_target_metres']=.09
recipe_path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
