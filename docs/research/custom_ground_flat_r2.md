# Flat custom Earth review — 2026-10-04

State: **PROPOSED**, not installed. Supersedes the raised-ground part of
`custom_grass_sparse_r1.md`; previous source/review folders remain intact.

Author: "No raised shingles for the goddamn earth tiles none ... models for grass
and groundcovers ... spread on the surface like we did for rocks ... No bending
or distorting the tiles."

## Correction

The old renderer used native single-frame headroom to solve a raised ground dome.
That created the rejected overlapping shingle/heap appearance. Native frame height
is sprite padding, not a requirement to raise or distort the replacement ground.
`render_ground.py` now always passes zero surface height for all ground families.

The isolated R2 driver additionally creates every Earth surface from exactly four
coplanar vertices at Z=0. It removes the ground normal-map link for this review.
Both supplied Poly Haven Grass Medium libraries are instanced on the surface.
Library 02 uses names `grass_medium_02_a` through `_e`, which the older LOD1-name
lookup did not find. R2 inventories and selects its actual objects explicitly.
No model vertices are reshaped. Instances use translation, Z rotation and uniform
scale only; larger source plants receive a uniform normalization to short height.

The background remains the supplied Withered Grass material, with dry tint.
Three or four jittered surface clumps appear in each frame. Grass is short and
sparse, with exposed soil; roots are on the flat surface, not on a raised tile.

## Reproduce

From this repository, using headless Blender and the ignored source assets:

```text
blender -b --factory-startup -P tools/custom_ground_flat_r2.py -- --type earth --ss 4 --samples 24
python tools/finish_flat_ground_r2.py
```

Outputs: ignored `work/custom_ground_flat_r2/`, with comparison, 152 native-sized
frames, grass-only passes, recipe, source-object inventory and checks. The finisher
also copies review evidence into `Downloads/Byzantine Flat Sparse Ground R2`.
No game launches, installation or production package writes occur.

## Checks and limits

- All 152 Earth ground meshes: four vertices, one face, Z minimum/maximum zero.
- 530 grass instances; both libraries used. Grass-only pixels exist in every frame.
- All 152 final sprites retain native widths/heights and original metadata pivots.
- The 64x32 ground diamond remains opaque, with normal transparent sprite padding.
- Grass height approximately 2.84–5.21 native pixels; mean alpha-weighted ground
  coverage about 0.91%, ranging 0.30–2.17%. These are diagnostics, not acceptance.
- Preview inspected: single frames show flat diamonds rather than raised heaps.

Still open: author's density/color review, Earth-and-Stones counterpart, mixed
terrain transitions, tile slicing/runtime staging and eventual in-game acceptance.
No claim that every grass brush or the currently installed terrain has been fixed.
The original `finish_frames.py` remains unchanged. The script records its input
hash and hashes for supplied source blends and native frame specs.

Source provenance/license verification: existing Grass Medium 01, Grass Medium 02
and Withered Grass entries in `CREDITS.md` (official Poly Haven CC0 pages).
