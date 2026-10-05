"""Half R5's grass roots; preserve its height, materials and cross-tile scatter."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
driver_source=ROOT/'tools/preview_grass_additions_r5.py'
code=driver_source.read_text(encoding='utf-8')
for old,new in (('grass_additions_r5','grass_additions_r6'),('range(192)','range(96)'),("'clumps_per_patch':192","'clumps_per_patch':96")):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(driver_source),'exec'))
recipe_path=ROOT/'work/grass_additions_r6'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(recipe_path.read_text());recipe['source_hashes'][str(driver_source.relative_to(ROOT))]=hashlib.sha256(driver_source.read_bytes()).hexdigest()
recipe.update(density_fraction_of_r5=.5,average_clumps_per_tile=6)
recipe_path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
