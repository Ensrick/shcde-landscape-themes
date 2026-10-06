"""Prepare the larger periodic grass field with vectorized distance checks."""
from pathlib import Path
import hashlib
import json
import random
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
baseline = ROOT / 'work/mediterranean_grass_r7/manifest.json'
old = json.loads(baseline.read_text())
size, period, cell = 240 * 256, 16., .0625
prefix = len(old['placements'])
assert prefix == 60 * 256
points = np.empty((size, 2), dtype=np.float64)
points[:prefix] = [(p['root'][0] + 4., 4. - p['root'][1]) for p in old['placements']]
buckets = {}
for i, (a, b) in enumerate(points[:prefix]):
    buckets.setdefault((int(a / cell), int(b / cell)), []).append(i)
rng = random.Random(90270)
# Each old root consumed32 candidate pairs. Preserve the random stream.
for _ in range(prefix * 64):
    rng.random()
offsets = [(a, b) for a in range(-3, 4) for b in range(-3, 4)]
started = time.monotonic()
for index in range(prefix, size):
    candidates = np.array([(rng.uniform(0, period), rng.uniform(0, period)) for _ in range(32)])
    cells = np.floor(candidates / cell).astype(int)
    nearest = np.full(32, 2.)
    query_ids, neighbor_ids = [], []
    for q, (ix, iy) in enumerate(cells):
        for dx, dy in offsets:
            found = buckets.get(((int(ix) + dx) % 256, (int(iy) + dy) % 256), ())
            neighbor_ids.extend(found)
            query_ids.extend([q] * len(found))
    if neighbor_ids:
        query_ids = np.asarray(query_ids, dtype=np.intp)
        delta = np.abs(points[np.asarray(neighbor_ids)] - candidates[query_ids])
        delta = np.minimum(delta, period - delta)
        np.minimum.at(nearest, query_ids, np.einsum('ij,ij->i', delta, delta))
    a, b = candidates[int(np.argmax(nearest))]
    points[index] = a, b
    buckets.setdefault((int(a / cell), int(b / cell)), []).append(index)
    if (index + 1) % 8192 == 0:
        print('SCATTER_ROOTS', index + 1, 'seconds', round(time.monotonic() - started, 1), flush=True)
out = ROOT / 'work/mediterranean_grass_r8'
out.mkdir(parents=True, exist_ok=True)
result = {'points': points.tolist(), 'root_count': size, 'period': period,
          'seed': 90270, 'best_candidates': 32, 'fine_cell': cell,
          'prefix_roots': prefix,
          'baseline_sha256': hashlib.sha256(baseline.read_bytes()).hexdigest(),
          'helper_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'seconds': time.monotonic() - started}
(out / 'scatter.json').write_text(json.dumps(result) + '\n')
print('SCATTER_COMPLETE', result['seconds'], flush=True)
