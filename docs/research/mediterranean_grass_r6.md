# Grass R6: softer light clumps and scattered dry plants, 2026-10-06

State: PROPOSED, review only; no native tile export or install. Baseline R5
`d50b934` and all its media remain intact. Author: "The lighter clumps will
need to be less saturated". Added author direction: "make some on the thick and thin look dark/dead, and do the same for the oasis". Changes stay on copied 3D grass shaders.

## Settings and preservation

Retain R5 base palette, random per-clump Value0.85–1.15 and Hue0.498–0.502.
Keep its saturation remap1.02–0.98, then multiply by a brightness-linked
factor. For Object Info Random <=0.5 (Value<=1.0), the multiplier is exactly1.
For Random0.5–1.0 it falls linearly from1 to0.80. The brightest clumps thus
use Saturation0.784 rather than0.98; darker clumps retain their shader colour
exactly. This is a shader saturation setting, not a promise of a20% drop in
displayed-image HSV saturation. Both diffuse and translucent ramps change.

Do not alter geometry, placement,30/60/90 coverage, size, lighting or soil.
Keep the optional native sharpening comparison separate; it is not accepted.
Same verified CC0 source materials as R5; originals remain unchanged.

## Sparse dark/dry variant

An independently seeded draw per root (seed164000+index) selects about8% of
clumps for a muted dry-brown luminance ramp. Thin, Thick and Oasis share this
selection; adding cover keeps existing plants' variants unchanged. Every
source blade texture still drives detail, with source alpha/normal/roughness
unaltered. Dry palette stops are sRGB60/48/25,102/86/44,151/133/76,186/168/110.
Counts and per-source distribution are recorded, since8% of roots need not
be8% of visible field pixels. It is not a whole-tile darkening or grass removal.
The8% is an initial review choice, not an author-specified ratio.

The saturation-only render was interrupted when the author added the dry-plant
request, before a complete round or review board existed. Partial R6 raw
outputs are superseded by this complete render; R5 is preserved.

## Reproduce

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r6.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r6.py
```

The renderer applies checked edits directly to frozen R1, consolidating R5
settings rather than adding another nested wrapper. The composer verifies
source hashes, exact R5 placements/camera/light/palette/counts/scatter,
coverage and approved sunny-soil control. Native nonvegetation pixels must
stay identical in the optional finishing pass. Media and manifests live in
ignored `work/mediterranean_grass_r6/`; Download copies are in Byzantine
Mediterranean Grass R6. Current three-density board and same-density R5/R6
Oasis comparison must be visually inspected before delivery.

Pending: author saturation/dry-plant review,
independent tile variants/joins, transitions, export and installation.
Runtime/game, houses and trees remain unchanged.

## Complete result and review

Full rerender and composer pass: cover Thin29.51%, Thick59.35%, Oasis90.25%,
Earth0.09%, same as R5 to displayed precision. Placements, size, counts,
scatter, base palette, camera and light agree exactly with R5. Source hashes
pass. Approved soil control differs at most1/255 in a channel (mean0.0000114/255).
The optional finish preserves nonvegetation pixels. No installation.

Dry-root shares: Thin119/1472 (8.08%), Thick302/3712 (8.14%), Oasis726/9472
(7.66%). All four human-authored plant meshes occur in the dry pool. Earth's
ten occasional tufts happen to contain no dry draw. These are root shares,
not projected area. The same root index retains the same dry/green selection
between all terrain density families.

Inspected the three-density board and the all-family R5/R6 material comparison
at native size plus actual source-render closeups. Dry plants appear as
isolated brown/dark clumps with retained blade texture, while the lighter
living clumps have softer colour. Main board has no optional extra native
sharpening. `plant_material_comparison.png` uses R5 left, R6 right. The
comparison and numerical checks establish a reviewable candidate, not author
approval or completed tile-join/export verification.
