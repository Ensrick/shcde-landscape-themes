"""R7: fewer short dry clumps, wider irregular gaps; retain the R6 ground."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'tools/custom_grass_scatter_r6.py'
code = source.read_text(encoding='utf-8')
old_bag = """    bag=sorted(protos,key=lambda p:p.name)
    for name in ('grass_medium_01_geonodes_mid_c_LOD1','grass_medium_01_geonodes_small_b_LOD1','grass_medium_02_a'):
        bag.append(lookup[name])"""
new_bag = """    names = (
        'grass_medium_01_geonodes_large_a_LOD1',
        'grass_medium_01_geonodes_large_b_LOD1',
        'grass_medium_01_geonodes_mid_a_LOD1',
        'grass_medium_01_geonodes_mid_b_LOD1',
        'grass_medium_01_geonodes_mid_c_LOD1',
        'grass_medium_01_geonodes_small_a_LOD1',
        'grass_medium_01_geonodes_small_b_LOD1',
        'grass_medium_02_a', 'grass_medium_02_b', 'grass_medium_02_c')
    bag = [lookup[name] for name in names]"""
assert code.count(old_bag) == 1, 'R6 source changed; review the inherited scatter'
code = code.replace(old_bag, new_bag)
for old, new in (
    ('custom_grass_scatter_r6', 'custom_grass_sparse_r7'),
    ('count=(16,16)', 'count=(10,10)'), ('count==16', 'count==10'),
    ('len(bag)==16', 'len(bag)==10'),
    ('Best of 12', 'Best of 20'), ('len(candidates)==12', 'len(candidates)==20'),
    ('best-of-12', 'best-of-20'),
    ('16 clumps per frame', '10 clumps per frame'),
    ("'clumps_per_tile':[16,16]", "'clumps_per_tile':[10,10]"),
    ("inputs=[ROOT/'tools/custom_grass_sparse_r7.py',", "inputs=[ROOT/'tools/custom_grass_sparse_r7.py',ROOT/'tools/custom_grass_scatter_r6.py',"),
    ('IRREGULAR_GRASS_COMPLETE', 'SPARSE_GRASS_COMPLETE'),
):
    assert old in code, f'Missing inherited setting: {old}'
    code = code.replace(old, new)
exec(compile(code, str(source), 'exec'))
