# Grass R7: smaller blades and lighter dry clumps, 2026-10-06

State: PROPOSED. Baseline R6 `419bb0d` is preserved. Author: "Too dark I think".
Interpreted as the newly introduced dark/dead clumps being too dark; show one
local correction while preserving the green grass rather than changing every
material at once. No export, installation or in-game acceptance.

## Palette correction and size request

Lift the copied 3D dry-plant luminance palette toward lighter dry brown/tan:

| Ramp position | R6 sRGB | R7 sRGB |
|---|---|---|
| 0 |60/48/25|92/78/44|
| .12 |102/86/44|140/121/72|
| .40 |151/133/76|182/164/108|
| .80 |186/168/110|213/196/143|

Original source blade texture luminance still drives these stops. Living
plants' palette, value/hue variation and brighter-clump desaturation remain
identical to R6. Dry-root selection still uses seed 164000+index and an 8% draw;
root positions are preserved as a prefix. Counts are recalibrated for smaller
plants. Keep Thin/Thick/Oasis 30/60/90, almost-bare Earth,
camera/light, soil and original PBR normal/roughness/alpha unchanged.
Optional native sharpening stays separate and has not been chosen.
Same verified CC0 plant/soil sources; no originals modified.

## Smaller blades

Additional author request: "Also, can you make the grass blades smaller".
Uniformly scale all source grass plants by 0.85 relative to R6 (15% smaller).
This changes both blade size and clump footprint. Keep source texture maps
and the living-grass shader intact. A shared prefix of the same periodic
scatter is extended to a maximum 60 clumps/tile so enough smaller plants are
available for the 90% Oasis target; no roots move. Dry selection stays per
index, independent of size or density.

For each family, render isolated alpha first and measure actual cover. Retune
root count by the occupancy estimate n*log(1-target)/log(1-measured); allow
up to 5 probes and stop within 0.5 percentage point of 30/60/90. Fail rather than
silently missing the target. Keep the final silhouette alongside the colour
render. This is local density calibration, not native tile/edge validation.
The earlier palette-only raw run completed before the size request was applied;
no review board was delivered. Its raw outputs are superseded by this complete
size-and-palette round.

## Reproduce

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r7.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r7.py
```

Checked edits are consolidated directly onto frozen R1. Composer verifies
source hashes, cover, R6 root prefix/scatter/base palette/camera/light,
exact 0.85 size ratio,
dry selection and living-green parameters; soil control and optional finishing
preservation remain checked. Evidence in ignored `work/mediterranean_grass_r7/`
and Download copies Byzantine Mediterranean Grass R7. The density board and
`plant_material_comparison.png` (R6 left, R7 right) need visual inspection.

Pending: author brightness/size review,
independent tile variants/joins, transitions, export and installation.
Runtime/game, houses and trees remain unchanged.

## Complete render and review

Measured projected cover: Thin 29.85%, Thick 60.05%, Oasis 90.04%, Earth 0.06%.
Final counts are 2,048 / 5,237 / 13,056 roots across the periodic field
(8 / 20.46 / 51 clumps per tile). Thick required one count adjustment;
Thin and Oasis reached tolerance on their initial size-compensated counts.
The recorded calibration history makes this reproducible rather than an
unmeasured density guess. Actual plant height is 11.76–24.09 native pixels.

All source hashes, root-prefix and 0.85 size-ratio checks pass. Green material
parameters, dry selection seed, scatter rules, camera and lights match R6.
Soil control differs at most 1/255 in one channel (mean 0.0000111/255).
Optional finishing preserves nonvegetation pixels. Dry-root shares are
8.15% / 7.94% / 7.79%; all four plant sources appear in the dry pool.

Inspected the three-density board at native size and actual render closeups,
and the R6/R7 comparison. Smaller blades retain recognizable texture;
dry clumps are lighter brown without recolouring the living green shaders.
Main board has no optional extra native sharpening. This is a reviewable
candidate, not author approval, final tile joins, export or installation.
