"""Review appended mixed-size pebbles and stronger shared sunlight."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
reference=ROOT/'tools/preview_mediterranean_grass_r14.py'
code=reference.read_text(encoding='utf-8')
for old,new,count in (
    ('work/mediterranean_grass_r14','work/mediterranean_grass_r15',1),
    ('Byzantine Mediterranean Grass R14','Byzantine Mediterranean Grass R15',1),
    ('Smaller embedded pebbles - independent layouts','More mixed-size pebbles + stronger sunlight',1),
    ('R13 - large raised stones','R14 - approved pebble baseline',1),
    ('R14 - small embedded stones','R15 - more pebbles + sunlight',1),
    ("f'work/mediterranean_grass_r13/{key}_native.png'","f'work/mediterranean_grass_r14/{key}_native.png'",1),
    ("stones['field_root_count'] == 64 and stones['size_metres_range'] == [.08,.18]",
     "stones['field_root_count'] == 192 and stones['size_metres_range'] == [.045,.23]",1),
):
    assert code.count(old)==count,(old,code.count(old))
    code=code.replace(old,new)
start=code.index('earth_delta =')
end=code.index("''' + code[end:]",start)
code=code[:start]+'''# All four types intentionally receive the same stronger sunlight.
for family in checks['families'].values():
    assert family['mean_native_luma_after'] > family['mean_native_luma_before']*1.05
    assert family['near_white_fraction'] < .001
baseline=json.loads((ROOT/'work/mediterranean_grass_r14/manifest.json').read_text())
for key,stones in manifest['stones'].items():
    assert stones['placements'][:64] == baseline['stones'][key]['placements']
    assert stones['material'] == baseline['stones'][key]['material']
    assert stones['added_size_mix'] == {'small':64,'medium':48,'larger':16}
    assert len(stones['placements'])==192
checks['preserved_r14_stones']={'pass':True,'per_family':64,'added_per_family':128}
assert manifest['lighting']['sun_energy']==12.
''' + code[end:]
scope={'__file__':str(reference),'__name__':'r15_preview'}
exec(compile(code,str(reference),'exec'),scope)
