# Short, spread-out, dry brown grass — R5, 2026-10-04

State: PROPOSED, not installed. Author on R4: "That's pretty good, but make the
grass short, spread out", followed by "Also much dryer and brown". This confirms
the actual source-mesh grass direction, not final in-game acceptance.

R5 retains the supplied Grass Medium 01/02 source meshes, flat four-vertex soil
plane, orthographic camera, native frame dimensions/pivots and soil material.
No Leafy Grass cover texture, displacement, ground dome or grass mesh distortion.

Changes are in the 3D scatter/material recipe:

- Uniformly shorter source clumps, approximately 3.66–6.17 native pixels high,
  versus R4's 5.16–9.87 pixels.
- 14–18 smaller clumps per frame, spread over distinct jittered 5x5 sites.
  Whole-clump bounds constrain roots to the tile; the old inner-ring clamp is gone.
- Source dry-material setting 0.95, modest desaturation, warm brown tint.
  The original alpha, texture detail and blade geometry are preserved.

All 152 Earth frames rendered; 2,410 rigid clump instances. Grass-only coverage
averages 13.72%, ranging 6.76–23.22%. All frames contain grass and retain opaque
native ground diamonds. Ground vertex minimum/maximum Z remains zero.
These are checks of the candidate, not acceptance of appearance in the game.

## Reproduce

```text
blender -b --factory-startup -P tools/custom_grass_short_r5.py -- --type earth --ss 4 --samples 24
python tools/finish_grass_short_r5.py
```

Ignored outputs: `work/custom_grass_short_r5/`, including all 152 sprites,
grass-only passes, recipe/source hashes/checks and `short_dry_comparison.png`.
Downloads copy: `Byzantine Short Dry Grass R5`.

Comparison: R4 left, R5 right; fields are native-sized. Lower detail uses the
original 4x Cycles frames at identical scale, not resized native pixels.
Prior rounds remain intact. No production/game files changed.

Pending: author density/height/colour review, Earth-and-Stones counterpart,
mixed-family transitions, installation and in-game acceptance. L-06 stays open.
