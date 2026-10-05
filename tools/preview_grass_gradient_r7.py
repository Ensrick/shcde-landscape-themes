"""R6-style sharp grass with decreasing density on Thick/Thin/Earth surfaces."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
driver_source=ROOT/'tools/preview_grass_additions_r5.py'
code=driver_source.read_text(encoding='utf-8')
for old,new in (
    ('grass_additions_r5','grass_gradient_r7'),('range(192)','range(96)'),
    ('enumerate(patches[patch])',"enumerate(patches[patch][:family['clumps_per_patch']])"),
    ("'clumps_per_patch':192", "'family_clumps_per_patch':{n:f['clumps_per_patch'] for n,f in plan['families'].items()}"),
):
    assert old in code,old;code=code.replace(old,new)
# The R5 wrapper edits the R1 rendering loop; these bounded replacements are
# injected into that loop immediately before R5 executes it.
hook='''
code=code.replace('cover.hide_render=calibrate',"cover.hide_render=calibrate or not family['include_groundcover']")
code=code.replace("'radius_metres':radius}","'radius_metres':radius,'visible':family['include_groundcover']}")
'''
anchor="exec(compile(code,str(source),'exec'))"
assert anchor in code;code=code.replace(anchor,hook+'\n'+anchor)
exec(compile(code,str(driver_source),'exec'))
path=ROOT/'work/grass_gradient_r7'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(path.read_text());recipe['source_hashes'][str(driver_source.relative_to(ROOT))]=hashlib.sha256(driver_source.read_bytes()).hexdigest()
recipe.update(baseline='author-approved Oasis R6 d22e577',density_order={'oasis':6,'thick':4,'thin':3,'earth':2})
path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
