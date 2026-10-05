# Oasis and tree palette review — 2026-10-04

State: PROPOSED, local preview only. No production or installed files changed.
Approved short dry Earth R7 (`cb05f10`, approval `2408366`) remains unchanged.

## Author direction

- Oasis initially described as too bright/clashing; latest clarification takes
  precedence: "Still very green, but bright, not dark" and "Lush and bright,
  not dark". Keep its brightness and green identity; soften palette separation.
- "The cypress trees are a bit too bright in-game."
- "So are the aleppo pines, but just by a bit."

## Oasis candidate (L-07)

All 152 existing SH1 DE green-grass frames (305–456 mapped to Oasis 457–608)
receive a deterministic colour treatment: `Y + 0.85*(RGB-Y)` plus a small
luma-neutral cooler tint. This retains the original detail, rect and alpha,
without image generation, blur, resampling or perspective changes. Native
pixels and derivatives remain local and are not redistributable.

Mean source luma: 100.012; candidate: 99.965 (99.953% retained). The script
checks every source RGBA hash, exact alpha, and brightness within 0.5%.
Thin/Thick Scrub are shown unchanged for comparison. These are offline sprite
composites; native game lighting and terrain joins are not simulated.

## Tree candidate (L-08)

Fresh current/proposed Cycles renders use preserved `forest_r7` scenes for
Pine 02, Cypress 01 and Cypress 03. Mature standing frame 13 is compared from
45 and 225 degrees, at 30-degree camera elevation. Samples, camera, scene,
materials, geometry and pose match within each comparison.

All actual light energy and world illumination are multiplied by 0.88 for
pine and 0.72 for cypress. These are linear lighting multipliers, **not claimed
percent reductions in visible sprite brightness**. The composition script
measures the actual rendered result, requires unchanged alpha, preserved
normalized contrast and a smaller pine correction than cypress.

Source scene hashes and material digests are checked; scenes are read-only and
never saved. This round does not export all six shapes or any lifecycle atlases.
Review before propagating changes to the complete forest set.

All 12 renders completed and both comparison sheets were inspected. Measured
opaque-pixel brightness reduction: Pine 02 **5.94–5.99%**; Cypress 01
**14.83–14.85%**; Cypress 03 **14.45–14.57%**. Alpha is byte-identical in every
pair. Normalized contrast is retained (ratios 1.008–1.024). These checks establish
a review candidate, not acceptance in game. All 152 Oasis baseline PNG hashes
also match the existing staged 0.2.6 source artwork.

## Reproduce and review evidence

```text
python tools/preview_oasis_harmony_r1.py
blender -b --factory-startup -P tools/preview_foliage_balance_r1.py
python tools/compose_foliage_balance_r1.py
```

Ignored outputs: `work/palette_balance_r1/` contains `oasis_comparison.png`,
`oasis_recipe.json`, 152 candidate sprites, tree render pairs, `trees/recipe.json`,
`tree_checks.json`, and front/reverse comparisons. Downloads review copies:
`Byzantine Palette Balance R1`.

Pending: grass preview decision, selected-tree full lifecycle render, terrain
joins, installation from a committed package, and author in-game acceptance.

## Tree preview verdict — 2026-10-04

Author: "The trees are good too." This approves the tree brightness previews
from candidate `7cae16d`: about 6% dimmer pine and 15% dimmer cypress, with
foliage contrast retained. Preserve these lighting settings and the comparison
images as the baseline for the full forest export. This is preview approval;
the corrected tree set is not installed and in-game acceptance remains pending.
The later Oasis corrections are tracked separately in oasis_harmony_r2.md and
grass_additions_r2.md; they do not revoke this tree approval.
