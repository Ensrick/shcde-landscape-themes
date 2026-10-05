# Sparser sharp Oasis vegetation — 2026-10-04

State: PROPOSED, not installed. R5 (`a0a3630`) received the author's direction:
"That's a lto better, make it more sparse. Are all grass tiles the same?"
R5 height and crisp pixel treatment are retained; density is reduced.

**Author approved this spacing preview on 2026-10-04: "Ok! This is good",**
against `d22e577`, and requested the same treatment with decreasing density
on the dry grass types. Preserve this round and its review media. Full-frame
packaging, installation and in-game acceptance are still pending; the dry
variants are tracked in grass_gradient_r7.md.

## Change and variation

96 roots per periodic 4x4 patch instead of 192, averaging **6 clumps per tile
instead of 12**. The retained roots are the first half of the same deterministic
best-candidate sequence, so the spacing remains continuous over the larger
patch, with no inset at individual tile boundaries. Four seeds give four
different patch layouts. All use the same four source grass clump shapes,
height settings and palette, with varied positions and orientations. Local
counts vary from 3 to 8 rather than repeating identical individual tiles.
The small flat Leafy Grass patch is unchanged.

This preview covers **Oasis macro tiles only**. Thin Scrub, Thick Scrub and
dry Earth remain separate treatments with their own base textures and palettes;
the R5/R6 sharpness pipeline has not yet been propagated to those families.
The underlying Oasis short-grass texture is unchanged. Only the added model
clumps have been thinned.

## Evidence and checks

64 macro frames, 384 grass clumps. Blade heights **10.65–21.79 native pixels**;
the same highest-alpha supersample resolve and alpha-normalized sharpening
as R5. All visible additions remain opaque. Added alpha area falls from
54.27% to **29.32%** of original opaque ground area (including silhouette
outside the ground). About 17.37% of opaque base pixels visibly change.
Mean added RGB remains within 3.58/255 of its base per channel.

111 roots lie within 0.08 m of a tile boundary. No raw render touches the
canvas border; cross-tile foliage is intact. Source hashes, original ground
alpha, untouched base pixels and exact ground anchors pass all 64 frames.
The same top/side/bottom padding and adjusted pivots as R5 must be used when
packaging. Source licences and geometry/material distinctions remain in
grass_additions_r1.md and CREDITS.md.

Inspected comparison: R5 left, sparser R6 right, native-size terrain patches
above and enlarged native pixels below. Primary output:
`work/grass_additions_r6/sparser_sharp_vegetation_comparison.png`.
Downloads review copy: `Byzantine Grass Additions R6`. Earlier rounds remain
preserved; this is a review candidate, not in-game acceptance.

## Reproduce

```text
python tools/preview_oasis_harmony_r3.py
python tools/compose_grass_additions_r6.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r6.py -- --calibrate --samples 32
python tools/compose_grass_additions_r6.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r6.py -- --samples 32
python tools/compose_grass_additions_r6.py
```

R6 scripts reuse R5 with bounded density/output replacements. R5 plan/frames
are needed for comparison. Ignored R6 folder contains recipes, hashes, plan,
calibration, raw renders, frames and checks. Pending: author review, remaining
frames, other grass families, terrain joins, metadata-aware packaging and
in-game acceptance. No game launch or installation; trees/dry Earth unchanged.
