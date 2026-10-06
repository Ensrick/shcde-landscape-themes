# Bare soil R4 — sharper, drier and more sunlit

State: **PROPOSED**, material preview only, not installed or exported as tiles.
Builds on the R3 direct-source 4m render, preserving every previous round.
Author, 2026-10-06: "Can you sharpen it a bit, and make it look more arid
and sunlit?"

## Bounded changes

- Same credited Poly Haven Dirt source maps, same 4m period, same world
  position/sample phase, same flat four-vertex ground, no displacement or grass.
- Same 30-degree elevation/45-degree orientation orthographic view, framing,
  2048x1024 render and 512x256 native equivalent, Cycles64 samples, Standard view.
- Material HSV saturation0.90, value1.12. Original albedo still supplies the
  soil structure; no high-pass removal, pixel scatter or sample averaging.
- Sun2.6 instead of1.8; world strength1.45 instead of1.65, with linear
  colour0.78/0.77/0.72. Sun direction unchanged. Stronger direct illumination
  retains visible grain; slightly quieter saturation produces a drier tone.
- Roughness has a minimum0.85; specular IOR level0.12 instead of0.20, to
  reduce a moist appearance. Source normal-map strength remains1.0.
- Blender compositor `Diamond Sharpen`, factor0.10. Raw and sharpened renders
  both saved, so the finish can be compared independently. This is a render
  finish, not a modified source photograph. On Blender5.2 the filter is chosen
  through its `Type` menu input; `filter_type` is the older API.

## Review and reproduction

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_dirt_arid_r4.py -- --type earth --samples 64
python tools/preview_dirt_arid_r4.py
```

Ignored outputs `work/dirt_arid_r4/`: original camera/material input hashes,
arid_raw.png, arid_sharp.png, same-location arid_before_after.png, a genuine
render close-up, native proofs and checks.json. Downloads copy:
`Byzantine Dirt Arid R4`. Source files and the R3 images remain untouched.

Inspected full raw/render close-up and before/after. Mean native luminance
112.84 ->120.07 (+6.4%); adjacent-pixel luminance difference3.03 ->3.56
(+17.4%), a diagnostic for added definition, not artistic acceptance. No
native channels clip to0/255. At full render resolution97 of2,097,152 pixels
have a clipped channel; no broad blown highlights were observed. Do not
equate stronger pixel gradients with better art without visual inspection.

This is still the common bare-soil material review. Author appearance review,
anti-repetition/native neighbour routing and terrain-family overlays remain
pending. No game launch, runtime change or installation. Existing terrain,
trees, rocks and houses untouched. See ../PBR_GROUND_WORKFLOW.md for the
common-soil tileset plan and the full agent workflow.
