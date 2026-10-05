"""Eight larger upright/low mesh clumps, warm palette and full tip headroom."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/preview_grass_additions_r1.py'
code=source.read_text(encoding='utf-8')
for old,new in (
    ('work/grass_additions_r1','work/grass_additions_r3'),
    ('enumerate(zip(protos,meshes))','enumerate(list(zip(protos,meshes))*2)'),
    ('height=.07 if k==1 else .13','height=.14 if k%4==1 else .27'),
    ('scale=min(1.10,height/native_h)','scale=min(2.40,height/native_h)'),
    ('angle=rng.uniform(0,2*math.pi);radius=.085','angle=rng.uniform(0,2*math.pi);radius=.11'),
    ("'clumps_per_tile':4", "'clumps_per_tile':8"),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
path=ROOT/'work/grass_additions_r3'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(path.read_text());recipe['source_hashes'][str(source.relative_to(ROOT))]=hashlib.sha256(source.read_bytes()).hexdigest()
recipe.update(blade_height_target_metres=.27,low_clump_height_target_metres=.14,top_padding_pixels=16,
              grass_alpha_not_clipped_to_base=True)
path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
