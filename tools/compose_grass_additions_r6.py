"""Compose a sparser candidate with R5's unchanged sharp native pixel treatment."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/compose_grass_additions_r5.py'
code=source.read_text(encoding='utf-8')
for old,new in (
    ('grass_additions_r5','grass_additions_r6'),('Byzantine Grass Additions R5','Byzantine Grass Additions R6'),
    ('work/grass_additions_r4','work/grass_additions_r5'),
    ('assert min(counts)>=6 and max(counts)<=19','assert min(counts)>=2 and max(counts)<=10'),
    ('assert boundary_roots>150','assert boundary_roots>70'),
    ('Oasis — lower height, solid sharp blades, continuous edge coverage','Oasis — fewer clumps, same crisp blades and height'),
    ('Previous — too tall and soft','Previous — denser R5'),
    ('Proposed — 40% height, crisp blade pixels','Proposed — half the clumps, same blade size'),
    ('crisp_continuous_vegetation_comparison.png','sparser_sharp_vegetation_comparison.png'),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
