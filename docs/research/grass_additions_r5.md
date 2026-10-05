# Shorter sharp grass with continuous edge distribution — 2026-10-04

State: PROPOSED, not installed. R4 (`6712893`) was rejected: "Too tall, not
sharp enough". Further requirement: "The distribution must be continuous
enough around the edges that it doesn't cause a tiled pattern". R3 and R4
are preserved for comparison, not accepted candidates.

## Height and crispness

Height is **40% of R4**, twice R3, with horizontal clump scale retained.
Projected height now ranges **10.65–21.80 native pixels**. The source meshes
and warmer Oasis R3 base remain the same; ground geometry stays flat.

The softness was not solely colour contrast: area averaging made the fine
supersampled ribbons transparent at native size. The new finisher selects a
real highest-alpha sample within each 4x4 supersample block, makes its native
pixel opaque when source alpha is at least 160/255, and discards weaker
samples. It then applies alpha-normalized colour sharpening at radius 0.45,
amount 1.25, avoiding transparent black halos. The layer uses solid pixels
and hard edges at native scale; enlarged review images use nearest-neighbour.
This deliberate crisp pixel treatment needs author review for aliasing.
The 1.65x 3D material palette contrast and separate grass/groundcover palette
calibration remain. No generated foliage or recolour of the original base.

## Continuous distribution

Previous passes scattered roots inside each tile with an inset, leaving
repeated margins. This pass generates 192 best-candidate roots over a whole
4x4 patch, measuring distances periodically across the outer patch boundary.
Each root belongs to the tile containing it; foliage can cross that tile's
edge without being cropped. Four independently seeded patches are generated.
Tile counts vary from **9 to 15 clumps**, 12 on average, without rows. **206
of 768 roots** lie within 0.08 m of a tile boundary. Density is controlled
across the larger patch rather than sixteen isolated cells. This reduces the
distribution's tile cues; terrain joins still require in-game review.

Sprites add 32 transparent rows above, 16 below, and 32 columns on each side.
Pivots are adjusted in both axes so the original ground anchor remains exact.
Additional bottom space fixed six cropped front-edge clumps found by the
canvas check. No raw render touches the final canvas boundary. Runtime
packaging must use these new dimensions and pivots, not old sprite metadata.

## Checks and evidence

64 macro frames, 768 grass clumps plus flat Leafy Grass material patches.
All original ground alpha retained; pixels outside the addition unchanged;
source hashes and exact ground anchors verified. Added alpha area is 54.27%
of the original opaque ground area, including above-ground silhouette.
About 33.33% of opaque base pixels change by over 8/255 in a colour channel.
All visible added pixels are opaque, with mean colour within 2.54/255 of the
base per channel. The eight-by-eight-tile before/after comparison was inspected
at native size; enlarged pixels below demonstrate the crisper edges.

Primary evidence: `work/grass_additions_r5/crisp_continuous_vegetation_comparison.png`,
`checks.json`, `plan.json` and render/calibration recipes. Downloads copy:
`Byzantine Grass Additions R5`. Source licensing and mesh versus flat material
distinctions remain in grass_additions_r1.md and CREDITS.md.

## Reproduce

```text
python tools/preview_oasis_harmony_r3.py
python tools/compose_grass_additions_r5.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r5.py -- --calibrate --samples 32
python tools/compose_grass_additions_r5.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r5.py -- --samples 32
python tools/compose_grass_additions_r5.py
```

The comparison also needs preserved R4 frames and plan. Generated outputs are
ignored in `work/grass_additions_r5/`. Pending: author review, remaining Oasis
frames, other grass families, joins, metadata-aware packaging and in-game
acceptance. No game launch or installation. Trees and dry Earth unchanged.
