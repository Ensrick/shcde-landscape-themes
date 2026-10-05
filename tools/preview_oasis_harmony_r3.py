"""Warm the R2 green towards yellow; retain colour, brightness and native detail."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/preview_oasis_harmony_r2.py'
code=source.read_text(encoding='utf-8')
for old,new in (
    ('work/oasis_harmony_r2','work/oasis_harmony_r3'),
    ('green=np.array([-7.,3.,-2.])','green=np.array([2.,1.,-4.])'),
    ('Byzantine Oasis Sunsoaked R2','Byzantine Oasis Yellow Green R3'),
    ('New — lush green, sunsoaked','New — warmer yellow-green, sunsoaked'),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
out=ROOT/'work/oasis_harmony_r3/recipe.json'
recipe=json.loads(out.read_text())
recipe['request']='A bit more yellowed; too much of a forest green'
recipe['input_hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))}
out.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
