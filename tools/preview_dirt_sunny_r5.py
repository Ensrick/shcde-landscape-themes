"""Same-location R4/R5 sunshine comparison, with the R4 finish unchanged."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/preview_dirt_arid_r4.py'
code = reference.read_text()
changes = {
    "'work/dirt_arid_r4'": "'work/dirt_sunny_r5'",
    "'work/dirt_pbr_r3/source_4m.png'": "'work/dirt_arid_r4/arid_sharp.png'",
    "'arid_sharp.png'": "'sunny_sharp.png'",
    "'arid_raw.png'": "'sunny_raw.png'",
    'Drier, more sunlit, lightly sharpened': 'Brighter, stronger sunlight',
    'arid_before_after.png': 'sunny_before_after.png',
    'arid_closeup.png': 'sunny_closeup.png',
    'arid_native.png': 'sunny_native.png',
    'Downloads/Byzantine Dirt Arid R4': 'Downloads/Byzantine Dirt Sunny R5',
}
for old, new in changes.items():
    assert old in code, old
    code = code.replace(old, new)
exec(compile(code, str(reference), 'exec'), {'__file__': str(reference), '__name__': '__main__'})
