# Tall, sharpened Oasis vegetation — 2026-10-04

State: PROPOSED, not installed. R3 (`cd7d9a9`) was rejected by the author:
"It's invisible. Make it tall, sharpened and visible" and "You need like 5x
the size or something". Earlier candidates remain preserved.

## Changes

Five times R3's blade height, twelve clumps instead of eight. Horizontal
footprint scale remains R3's; only the grass vertices' vertical placement is
scaled by five. This deliberately changes plant proportions, not the flat
ground or its perspective. Low clump target is 0.70 m; upright is 1.35 m.
Actual projected heights range from **26.61 to 54.50 native pixels**.
Irregular root placement, a flat Leafy Grass texture patch and supplied Grass
Medium 01/02 source meshes remain. Source licensing/inventory is in
grass_additions_r1.md and CREDITS.md.

Material palette contrast is expanded 1.65x about the median, then calibrated
on the model to the warmer Oasis R3 surface. At native-size finishing, a
one-pixel cardinal neighbour edge is added at 70% alpha using the winning
neighbour's colour, alpha is lifted 1.18x, and colour receives a normalized
alpha-aware unsharp pass (radius 0.65, amount 1.1). This makes thin rendered
ribbons thicker and sharper without black transparent-edge contamination.
It is deterministic filtering of rendered grass, not generated foliage.

64 transparent top rows permit taller tips. Pivot Y is adjusted to preserve
the original bottom-origin ground anchor; sprite width is unchanged. Original
ground alpha and pixels outside the filtered overlay are retained exactly.
Installation must package the adjusted dimensions and pivots from plan.json.

## Verification

64 Oasis macro frames rendered, 768 mesh clumps. Added alpha area divided by
the original opaque ground area averages 84.73%, **6.56x R3**. This measure
includes foliage extending above the original ground silhouette; it is not
the fraction of ground covered. About 35.34% of opaque base pixels change by
more than 8/255 in at least one channel. Average new silhouette area exceeds
1,078 pixels per frame. Mean added grass RGB stays within 3.46/255 of the base
per channel. All 64 frames pass source-hash, original-alpha, untouched-pixel
and exact-ground-anchor checks. Blender completion markers verified.

Inspected `tall_sharp_vegetation_comparison.png`: previous R3 left, proposed R4
right at native size, enlarged pixels below, and raw 4x render at bottom right.
The tall vegetation now visibly rises above the ground silhouette. Downloads
review copy: `Byzantine Grass Additions R4`.

## Reproduce

```text
python tools/preview_oasis_harmony_r3.py
python tools/compose_grass_additions_r4.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r4.py -- --calibrate --samples 24
python tools/compose_grass_additions_r4.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r4.py -- --samples 24
python tools/compose_grass_additions_r4.py
```

Ignored output in `work/grass_additions_r4/`: sources and hashes, recipe, plan,
calibration, raw renders, 64 composites, checks and comparison. Prior R3 frames
and checks are required for comparison. No game launch or installation.
Pending: author review, remaining frames, terrain joins, other grass families
and installation with adjusted metadata. Trees and dry Earth are unchanged.
