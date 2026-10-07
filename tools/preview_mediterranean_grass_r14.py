"""Compare smaller embedded stones and measure actual grass occlusion."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_mediterranean_grass_r13.py'
code = reference.read_text(encoding='utf-8')
changes = (
    ('work/mediterranean_grass_r13', 'work/mediterranean_grass_r14', 2),
    ('Byzantine Mediterranean Grass R13','Byzantine Mediterranean Grass R14',1),
    ('Common brighter sunlight + original limestone stones','Smaller embedded pebbles - independent layouts',1),
    ('R11 - previous lighting','R13 - large raised stones',1),
    ('R13 - brighter sun + stones','R14 - small embedded stones',1),
    ("f'work/mediterranean_grass_r11/{key}_native.png'", "f'work/mediterranean_grass_r13/{key}_native.png'",1),
)
for old,new,count in changes:
    assert code.count(old)==count,(old,code.count(old))
    code=code.replace(old,new)
start=code.index("stones = manifest['stones']")
end=code.index('board.save(',start)
code=code[:start]+'''
checks['stones'] = {}
seeds = set()
for key, stones in manifest['stones'].items():
    assert stones['third_party_source'] is None
    assert stones['field_root_count'] == 64 and stones['size_metres_range'] == [.08,.18]
    assert stones['seed'] not in seeds
    seeds.add(stones['seed'])
    visible = np.array(Image.open(OUT / f'{key}_stones_visible.png').getchannel('A')).astype(float)
    isolated = np.array(Image.open(OUT / f'{key}_stones_isolated.png').getchannel('A')).astype(float)
    # Holdout/filter edge residuals outside the stone silhouette are not stones.
    # Measure only the robust isolated footprint; bound antialias differences.
    footprint = isolated > 64
    fraction = float(np.minimum(visible, isolated)[footprint].sum()/isolated[footprint].sum())
    assert 0 < fraction < 1, (key, fraction)
    heights = [p['above_ground_height_metres'] for p in stones['placements']]
    assert min(heights)>0 and max(heights)<.05
    checks['stones'][key] = {'seed':stones['seed'], 'original_geometry':True,
        'visible_fraction_of_stone_alpha':fraction,
        'grass_occluded_fraction':1-fraction, 'isolated_footprint_alpha_threshold':64,
        'isolated_cover':float(isolated.mean()/255.),
        'above_ground_height_metres':[min(heights),max(heights)]}
assert checks['stones']['oasis']['visible_fraction_of_stone_alpha'] < checks['stones']['scrub']['visible_fraction_of_stone_alpha']
earth_delta = np.abs(np.array(Image.open(OUT / 'earth_render.png'), dtype=int) - np.array(Image.open(ROOT / 'work/mediterranean_grass_r13/earth_render.png'), dtype=int))
assert earth_delta.max() <= 1 and earth_delta.mean() < .1
checks['earth_protection'] = {'max_channel_delta': int(earth_delta.max()), 'mean_channel_delta':float(earth_delta.mean())}
''' + code[end:]
scope={'__file__':str(reference),'__name__':'r14_preview'}
exec(compile(code,str(reference),'exec'),scope)
