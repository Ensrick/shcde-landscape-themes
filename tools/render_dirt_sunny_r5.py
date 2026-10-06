"""R5 lighting-only lift of the author's sharp R4 dirt material."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
reference = ROOT / 'tools/render_dirt_arid_r4.py'
code = reference.read_text()
changes = {
    "'work/dirt_arid_r4'": "'work/dirt_sunny_r5'",
    "energy = 2.6": "energy = 5.0",
    "(.78, .77, .72, 1)": "(.84, .82, .75, 1)",
    "default_value = 1.45": "default_value = 1.65",
    "'sun': 2.6, 'sky': 1.45, 'sky_rgb': [.78, .77, .72]":
        "'sun': 5.0, 'sky': 1.65, 'sky_rgb': [.84, .82, .75]",
    "'arid_raw.png'": "'sunny_raw.png'",
    "'arid_sharp.png'": "'sunny_sharp.png'",
    "DIRT_ARID_R4_COMPLETE": "DIRT_SUNNY_R5_COMPLETE",
}
for old, new in changes.items():
    assert code.count(old) == 1, (old, code.count(old))
    code = code.replace(old, new)
scope = {'__file__': str(reference), '__name__': 'sunny_reference'}
exec(compile(code, str(reference), 'exec'), scope)
out = ROOT / 'work/dirt_sunny_r5'
manifest = json.loads((out / 'manifest.json').read_text())
manifest['inputs'][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['changes_from_r4'] = 'Lighting only; source maps, material, camera, scale, normal strength and sharpening identical'
manifest['baseline'] = 'work/dirt_arid_r4/arid_sharp.png'
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('R5_MANIFEST_COMPLETE', flush=True)
