# Young oak posture R6 — PROPOSED

Author, 2026-10-08: “Excellent, cane you make the young one less bent?
Maybe a bit shorter?” R5 developmental branching remains the preserved source
at30891e7. This round targets the labeled **young** stage (second growth column),
not sapling, medium or mature.

## Shape

Use the first source oak main stem's evaluated bone0, bone1 and bone263 heads
at frame0, with the original calibrated young scale. Measurements and source
hash are in stem_anchors.json. Interpolate their horizontal offsets relative
to the base with smoothstep, remove65% of that stem bend and clamp the offset
above the main branch junction. This retains a gentle curve and translates the
upper crown coherently rather than squeezing or independently moving branches.

Reduce vertical height by8%:3.84m to3.5328m. Preserve crown width, topology,
whole-card branch masks, source UVs/materials/textures, source light/camera,
all other ages and native animation key timing. Apply the same rest correction
to bark and foliage; scale original wind deltas by.92 for the shorter tree.
The ground-root position is unchanged. Source files and installed art are not
modified. R3, R4 and R5 remain separate checkpoints.

## Scope and verification

This is a **standing shape review**, not a complete revised lifecycle or atlas.
Young fall/contact/harvest remain frozen at R5; after shape approval they must
be derived and checked from the new shape before native export. Do not export
this review scene as a full lifecycle or install it. L-26 remains open.

Hash/provenance preflight; saved-scene reopen and complete preservation hashes;
UV/topology/material/key-curve checks;49 fractional standing poses for both
changed meshes, finite nonempty geometry and pinned wind roots. Render all25
wind excursion poses, allfour ages and allfour map rotations through the same
native-scale Cycles camera/lights. Root-align source and candidate comparisons;
no image resampling. Review normal and slower140ms-step gust playback using the
native pose table. GIF timing is illustrative, not a game timing change.

Reproduce from repository root, headless Blender5.2, threads2,
--background --disable-autoexec --python-exit-code 1:

1. --python tools/straighten_young_oak_r6.py -- build
2. --python tools/straighten_young_oak_r6.py -- check
3. --python tools/render_young_oak_r6.py
4. Bundled Python tools/preview_young_oak_r6.py

Do not overwrite a previous scene to retry; retain failed evidence separately.
Recipes/anchors are registered and credited before source use. Numerical gates
are not artistic approval. Author review, updated lifecycle, other source oak
shapes, native timing/export and live placement/growth/harvest remain pending.
