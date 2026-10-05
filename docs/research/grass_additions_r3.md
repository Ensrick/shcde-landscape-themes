# Larger visible Oasis vegetation — 2026-10-04

State: PROPOSED, not installed. Author request: "The added vegetation is not
noticeable. Make it taller and bigger and more of it". Builds on additions R2
(`1e3fe9c`); earlier candidates remain available. The warmer Oasis R3 base,
approved dry Earth R7 and tree brightness previews are preserved.

## Changes

Eight uniformly enlarged Grass Medium 01/02 mesh clumps per tile instead of
four. Upright target height is 0.27 m (was 0.18); low clump target is 0.14 m
(was 0.09). Uniform scale is capped at 2.40. The flat masked Leafy Grass patch
radius is 0.11 m instead of 0.085 m. Continuous best-candidate random roots
retain irregular gaps, without rows or a raised ground surface. Leafy Grass
is a texture patch, not a foliage mesh; the source inventory and CC0 licences
are documented in grass_additions_r1.md and CREDITS.md.

The previous finisher clipped added alpha to the native grass silhouette,
losing emerging blade tips. This pass allows new vegetation silhouette and
adds 16 transparent rows above the original sprite. Original ground pixels
move down by that padding, with normalized pivot Y adjusted to keep the
bottom-origin pixel anchor exactly unchanged. Sprite width remains unchanged.
Installation must use the new dimensions and pivots from plan.json; copying
the frames alone with old metadata would misalign them.

The warmer base palette is sampled and calibrated separately for mesh grass
and the flat groundcover on their 3D shader ramps. There is no finishing
recolour of the vegetation.

## Verification and review

64 Oasis macro frames rendered. Mean added coverage is **12.91%**, versus
3.34% in R2: **3.87 times greater**. Mean added grass colour differs from the
base by at most 6.19/255 per channel. Original alpha is retained under the
overlay; pixels with zero overlay alpha are unchanged. Ground anchors match
exactly for all 64 frames. Source hashes are checked before finishing.

`larger_vegetation_comparison.png` was inspected: prior R2 at left, proposed R3
at right, both at native scale. Lower examples show enlarged native pixels
and the original 4x raw vegetation layer. Review copy in Downloads:
`Byzantine Grass Additions R3`.

## Reproduce

```text
python tools/preview_oasis_harmony_r3.py
python tools/compose_grass_additions_r3.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r3.py -- --calibrate --samples 24
python tools/compose_grass_additions_r3.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r3.py -- --samples 24
python tools/compose_grass_additions_r3.py
```

Ignored outputs in `work/grass_additions_r3/`: plan, source inventory and hashes,
calibration, render recipe, raw renders, 64 composed frames, checks and review
media. The comparison also needs the preserved R2 outputs.

Pending: author review, remaining Oasis frames, Thin/Thick Scrub propagation,
terrain joins, packaging with the adjusted sprite metadata and author in-game
acceptance. No game launch, desktop control or installation occurred.
