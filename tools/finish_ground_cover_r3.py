"""Finish and check flat R3 groundcover candidates, no installation."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/finish_flat_ground_r2.py'
code=source.read_text(encoding='utf-8')
code=code.replace('custom_ground_flat_r2','custom_ground_cover_r3')
code=code.replace('Byzantine Flat Sparse Ground R2','Byzantine Groundcover R3')
code=code.replace('FLAT surface-scattered grass','FLAT groundcover patches')
code=code.replace('3–4 short tufts per tile','Leafy groundcover + clustered grass')
code=code.replace('exec(compile(code,str(original)', "code=code.replace('3–4 short tufts per tile','Leafy groundcover + clustered grass')\nexec(compile(code,str(original)")
exec(compile(code,str(source),'exec'),{'__file__':str(source),'__name__':'groundcover_finisher'})
