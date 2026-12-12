"""Check approved lighting against the batch export and unchanged R3 anchors."""
from pathlib import Path
import json
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TREES = ('pine01', 'pine02', 'pine03', 'cypress01', 'cypress02', 'cypress03')
result = {'baseline': 'forest_r3 geometry; approved R7 lighting previews',
          'geometry': {}, 'lighting': {}}

for tree in TREES:
    baseline = json.loads((ROOT/f'art/trees/staging/forest_r3/{tree}/checks.json').read_text())
    current = json.loads((ROOT/f'art/trees/staging/forest_r7/{tree}/checks.json').read_text())
    count = 0
    for view in ('45', '135', '225', '315'):
        a = baseline['views'][view]['proof']
        b = current['views'][view]['proof']
        assert len(a) == len(b) == 148
        for old, new in zip(a, b):
            for key in ('id', 'source', 'size', 'pivot'):
                assert old[key] == new[key], (tree, view, old['id'], key, old[key], new[key])
            count += 1
    result['geometry'][tree] = {'frames': count, 'unchanged_pose_size_pivot': True}

for tree in ('pine02', 'cypress01', 'cypress03'):
    for angle in (45, 225):
        approved = Image.open(ROOT/f'work/landscape_tone_r7/trees/{tree}_proposed_a{angle}.png').convert('RGBA')
        # The production canvas adds 84px vertically and batches four age columns.
        batch = Image.open(ROOT/f'art/trees/review/forest_r7/{tree}/_frames/wind_a{angle}_13.png').convert('RGBA')
        production = batch.crop((1536, 84, 2048, 684))
        a, b = np.array(approved), np.array(production)
        assert a.shape == b.shape
        common = (a[:, :, 3] > 240) & (b[:, :, 3] > 240)
        weights = np.array([.2126, .7152, .0722])
        before = a[:, :, :3][common] @ weights
        after = b[:, :, :3][common] @ weights
        ratio = float(after.mean() / before.mean())
        # Production sampling/denoising differs from the CPU review. This checks
        # gross exposure, not pixel equality or artistic approval.
        assert .95 < ratio < 1.05, (tree, angle, ratio)
        result['lighting'][f'{tree}/{angle}'] = {'mean_luminance_ratio': ratio,
            'approved_bbox': approved.getbbox(), 'production_bbox': production.getbbox()}

out = ROOT/'art/trees/review/forest_r7/production_checks.json'
out.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
