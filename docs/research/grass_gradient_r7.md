# Sharp grass with a dry-terrain density gradient — 2026-10-04

State: PROPOSED dry variants, not installed. The author approved the Oasis
R6 spacing preview (`d22e577`): "Ok! This is good", then requested the same
treatment on other dry grasses, with increasingly sparse cover. Preserve
`work/grass_additions_r6/` and the original approved custom Earth R7
(`cb05f10`) as checkpoints. Neither approval is in-game acceptance.

## Density and appearance

| Surface | Average clumps/tile | Actual local range | Added alpha area / original ground area |
| --- | ---: | ---: | ---: |
| Approved Oasis R6 | 6 | 3–8 | 29.32% |
| Thick Scrub | 4 | 2–6 | 20.07% |
| Thin Scrub | 3 | 2–5 | 15.31% |
| Dry Earth | 2 | 1–4 | 10.58% |

Area includes foliage extending beyond the original ground silhouette; it
does not mean that this fraction of the map is painted grass. All three new
families use the same source meshes, 10.65–21.78 native-pixel heights and
sharp opaque-pixel resolve as the approved Oasis candidate. Colour palettes
are assigned to copied 3D materials and calibrated separately per family.
Actual coverage decreases at every density step, checked numerically.

Continuous periodic best-candidate roots cover each 4x4 patch. The dry types
use prefixes of the same four seeded patterns as Oasis: 64, 48 and 32 roots
per patch. No tile inset or grid snapping. Every sampled tile still contains
at least one clump. Foliage crosses tile boundaries into transparent padding,
without cropped tips or repeated bare tile rims. Layouts vary across the
four patch patterns.

Thick/Thin Scrub retain the reviewed native surface pixels from
`landscape_tone_r7`. Their small flat Leafy Grass material patches also
remain. Dry Earth uses actual grass meshes only, with no flat leaf patch.
The original approved Earth R7 remains preserved; this is a new alternative
using taller, sharper and fewer clumps.

## Clean Earth base and readable brown shading

Render the established Withered Grass soil material alone on four-vertex
planes, all Z=0, with its normal-map connection removed. Ground texture
sampling uses the same global macro origins as the previous Earth render,
so it remains continuous across the constituent tiles. No dome, bent ground,
displacement or old grass geometry. The native soil finish uses a geometric
opaque ground diamond and a global linear RGB gain matching the approved
Earth R7 soil pixels where the old grass-only pass has alpha below 16/255.
The resulting mean soil RGB differs from that target by under 0.55/255.

Matching the Earth blades directly to pale soil made them difficult to see.
Their final palette instead comes from the approved Earth R7 vegetation:
composite pixels where its grass-only alpha exceeds 96/255, giving a mean
near [139.40,115.51,85.74]. This preserves a readable dry brown against the
pale [198.90,160.63,116.32] soil. It is shader calibration from existing
approved shading; the base soil is not recoloured to create grass.

## Evidence and verification

192 new macro frames, 576 grass instances: 256 Thick, 192 Thin, 128 Earth.
All are headless Cycles renders at 4x native resolution, 32 samples, using
the established 30-degree 2:1 projection and lighting. The same highest-alpha
pixel sample selection and alpha-normalized sharpening as R5/R6 are retained.
Visible additions are opaque. Mean output RGB stays within 2.34/255 for
Thick, 1.20/255 for Thin and 1.66/255 for Earth's vegetation palette.

Source hashes, zero-height Earth planes, original base alpha, untouched base
pixels and exact ground anchors pass. No raw render touches its canvas edge.
New metadata includes 32 transparent columns on each side, 32 rows above and
16 below, with adjusted pivots. Runtime packaging must use that metadata.
The Earth base is newly rendered clean soil; pixel preservation checks refer
to that new base, not the old Earth composite containing grass.

Inspected evidence in `work/grass_gradient_r7/`:

- `grass_density_gradient.png`: approved Oasis and three new dry variants,
  all at native pixel scale.
- `dry_grass_before_after.png`: each dry surface and its new grass layer.
- `plan.json`, `checks.json`, render/calibration recipes, soil render/finish
  recipes, source hashes, native frames and raw renders.

Downloads copy: `Byzantine Dry Grass Gradient R7`. Sources remain the
previously credited Grass Medium 01/02, Leafy Grass and Withered Grass assets;
see CREDITS.md. Native game texture derivatives remain local review inputs.

## Reproduce

Required earlier outputs: `legacy_terrain/stronghold/inventory.json`,
`landscape_tone_r7/terrain` for Thick/Thin surfaces, all approved
`custom_grass_sparse_r7` Earth frames and grass-only passes, and
`grass_additions_r6` frames/plan/checks for the unchanged Oasis reference.

```text
blender -b --factory-startup -P tools/render_grass_gradient_soil_r7.py -- --type earth --ss 4 --samples 32
python tools/compose_grass_gradient_r7.py --prepare
blender -b --factory-startup -P tools/preview_grass_gradient_r7.py -- --calibrate --samples 32
python tools/compose_grass_gradient_r7.py --calibrate
blender -b --factory-startup -P tools/preview_grass_gradient_r7.py -- --samples 32
python tools/compose_grass_gradient_r7.py
```

Generated outputs are ignored. Pending: author review, remaining single and
smaller-macro frames, Earth-and-Stones, mixed terrain joins, metadata-aware
packaging and in-game acceptance. No game launch, desktop control or
installation. Approved Oasis and tree appearance unchanged.
