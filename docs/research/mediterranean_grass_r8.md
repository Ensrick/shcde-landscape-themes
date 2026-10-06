# Grass R8: half-size plants, same coverage, 2026-10-06

State: PROPOSED, no export or installation. Baseline R7 `8f3290c` is preserved.
Author: "The individual grass bits are still too big, try reducing them to
50% their current size while keeping the coverage the same".

## Correction

Uniformly scale each source grass plant to 0.50 of R7 in all three axes.
This halves blades and clump footprint. Keep all R7 plant shaders, including
lighter-green desaturation and lighter dry-brown palette, unchanged. Retain
the dry selection seed/probability, approved sunny soil, camera and lights.
Do not scale the ground or camera and do not resize rendered plants in 2D.

Start with four times the final R7 root count for Thin/Thick/Oasis, because
half-scale plants have roughly a quarter of the projected area. Measure actual
isolated alpha and recalibrate within 0.5 percentage point of 30/60/90 using
the existing occupancy estimator. Source mesh shapes, alpha, normals and
roughness are unchanged. Earth retains ten occasional tufts, now half-size.

The periodic field remains 16 metres, seed 90270. Its first 15,360 roots
reproduce R7 exactly. After that prefix, use 0.0625 m search buckets and vectorized periodic
distance calculations in a separate NumPy helper; candidate draws/period remain.
This bounds search cost at the larger density. Exact prefix and size-ratio
checks must pass. Additional roots are new placements, not moved old roots.
The initial field has 240 clumps/tile available; calibration fails rather
than silently missing the cover target. Optional sharpening remains separate.

## Reproduce

```text
python tools/scatter_mediterranean_grass_r8.py
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r8.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r8.py
```

First reproduce R7 if its baseline manifest is absent. The helper checks and
records that manifest hash. NumPy is required in the preview Python environment.

Same verified CC0 sources; originals unchanged. Ignored evidence folder:
`work/mediterranean_grass_r8/`. Download copies: Byzantine Mediterranean Grass
R8. Source hashes, R7 root-prefix/0.50 height ratio, unchanged palettes/light/
camera/soil/variant seed and measured cover are checked. Review native-size
boards and source closeups, plus R7/R8 comparison, before delivery.
Pending: author size/coverage review,
native tile variants/joins, transitions, export and installation.
Runtime/game, trees and houses remain unchanged.

## Dense-field visibility refinement

The first ungrouped probe reached Thin29.77% at half-size, but its silhouette
render took about5 minutes between the prior family and the saved grass layer;
the following colour render took under10 seconds. Root-list visibility changes
were the expensive stage. Its completed partial images and original script are
preserved in `visibility_probe/`, not treated as the current full round.

Restart with128-root collections. Change visibility at collection level, with
individual overrides only for the partial last block (or Earth's sparse tufts).
Reset those overrides before the next family. This preserves the exact prefix
root selection and every shader/transform while reducing scene flag changes.
Hide collections for the soil control, rather than iterating all root flags.
The helper supplies the same16m periodic best-candidate method with the frozen
R7 prefix, using vectorized distance math for new roots. Neither optimization
is proof of appearance; numerical and visual comparisons remain required.

## Complete result and inspection

Measured cover: Thin29.77%, Thick59.84%, Oasis90.12%; Earth0.016%. Initial
fourfold counts all passed the half-percentage-point calibration tolerance:
8,192 / 20,948 / 52,224 roots (32 / 81.83 / 204 clumps/tile). Every R7 prefix
position agrees exactly; every prefix height is exactly0.50 of R7. Current
height is5.88–12.04 native pixels. All palettes, hue/value/desaturation settings,
dry seed/probability, camera/light and approved soil stay unchanged.

Hashes, cover, size/prefix and optional finishing checks pass. Soil control
maximum difference is1/255 per channel (mean0.0000146/255). About8% of roots
remain dry:7.67/7.99/7.96%. All four source plant meshes occur in that pool.

The helper prepared61,440 periodic roots in114s, including the frozen R7
prefix. Grouped visibility has480 collections of128 roots, plus only tail
object overrides. Thin silhouette preparation/render dropped from about5min13s
in the ungrouped probe to about11s after Earth in the grouped pass. The full
Blender pass finished in2min27s. Earth/Thin raw colour and alpha comparisons
against the preserved probe differ by at most1/255; the Earth alpha is exactly
identical. These are local performance/regression measurements, not a claim
about all Blender scenes or later native exports.

Inspected `three_grass_densities.png` at native scale and its actual render
closeups, plus `plant_material_comparison.png` (R7 left, R8 right). The scale
change is visible, with more smaller clumps rather than reduced coverage.
The main board has no optional extra native sharpening. Candidate is PROPOSED;
no author appearance approval, native tile join/export or installation yet.
