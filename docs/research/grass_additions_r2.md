# Yellow-green Oasis with clearer blades — 2026-10-04

State: PROPOSED, not installed. Request: "a bit more yellowed, it's too much
of a forest green" and "see it with my grass blades on top, matching the
surface color to add some texture to it". This continues Oasis R2 and additions
R1 (`cff69c6`, `3d7a652`) without overwriting either candidate. Thin/Thick Scrub,
approved sparse dry Earth and the separate tree lighting previews are unchanged.

## Surface colour: Oasis R3

Rebuild from original native green grass using the prior 1.05 chroma multiplier
and warm highlight lift. Replace the foliage tint [-7,3,-2] with [2,1,-4], made
luma-neutral in both cases. This restores some yellow to the green body rather
than adding a desaturated pale veil. Across 152 frames, mean brightness remains
about 1.09% above the original, and mean chroma is about 13.72% above it.
Size, alpha and pivots are unchanged. Source pixels remain local-only.

## Visible mesh blades: additions R2

Four supplied Grass Medium 01/02 mesh clumps and one small flat masked Leafy
Grass patch remain per tile. Upright uniform-scale target is now 0.18 m instead
of 0.13 m; the low clump target is 0.09 m instead of 0.07 m. Source shapes are
not stretched. Continuous best-candidate random root placement retains gaps.

Resample the warmer base's shade/midtone/highlight palette and recalibrate the
copied 3D shader colour ramps. Grass and groundcover are calibrated separately.
No finishing recolour of the rendered vegetation. Previous source licences and
material/geometry distinctions are in grass_additions_r1.md and CREDITS.md.

64 Oasis macro frames rendered, 256 mesh clumps and 64 flat patches. Added
coverage is **3.34%**, versus 2.02% in the earlier candidate. Mean added grass
RGB differs from its warmer base by at most **4.76/255 per channel**. Native
alpha and dimensions pass exact checks; base pixels remain beneath the sparse
layer. Input hashes are checked before finishing. Numerical matching supports
the candidate; author colour/texture review remains pending.

Comparison inspected: previous green/small clumps at left, warmer bare base
in the centre, warmer base with the new model blades at right. Lower row shows
enlarged native base/combined pixels and the original 4x addition render.

## Reproduce

```text
python tools/preview_oasis_harmony_r3.py
python tools/compose_grass_additions_r2.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r2.py -- --calibrate --samples 24
python tools/compose_grass_additions_r2.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r2.py -- --samples 24
python tools/compose_grass_additions_r2.py
```

Ignored outputs: `work/oasis_harmony_r3/` contains 152 warmer base frames and
recipe; `work/grass_additions_r2/` holds the plan, calibration, source hashes,
raw renders, 64 composites, checks and `yellow_green_blades_comparison.png`.
Downloads review copy: `Byzantine Grass Additions R2`.

Pending: author verdict, remaining single/smaller macro frames, terrain joins,
installation from a committed package and author in-game acceptance. No game
launch, desktop control or production-file change occurred.
