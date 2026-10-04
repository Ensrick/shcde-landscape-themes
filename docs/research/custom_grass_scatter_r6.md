# Consistent density, irregular grass spacing — R6, 2026-10-04

State: PROPOSED, not installed. Author: "That's better colorwise, Make sure the
tiles don't vary too much by density and keep them spread out, avoid rows of grass."

R5 short, dry brown source-mesh/material settings, flat ground, soil and camera
are retained. Only the scatter recipe changes. Previous rounds remain intact.

## Method

- Exactly 16 clumps per tile, with the same balanced mix of the supplied Grass
  Medium 01/02 source objects. Random choice no longer produces broad-clump tiles
  beside tiles composed mostly of slender plants.
- Uniform scale variation narrowed to 0.97–1.03 around each source's R5 short-height
  normalization. No blade reshaping or nonuniform scaling.
- Roots are chosen from admissible continuous random positions. The best of 12
  candidates maximizes separation from existing roots, including earlier adjacent
  tiles in the same macro. There is no grid, axis snapping or boundary clamping.
- Complete source-clump bounds must fit the tile and sprite frame. Infeasible
  candidates are rejected rather than moved onto a common row.

## Rendered checks

All 152 Earth frames rendered; 2,432 rigid grass instances. Every ground remains
four vertices, one flat face at Z=0. Native dimensions, pivots and opaque diamond
are preserved. Source inputs are hash-checked before finishing.

Grass-only alpha-weighted density now spans **13.06–14.73%**, mean 14.07%.
R5 spanned 6.76–23.22%. Density coefficient of variation dropped from about
24.0% to **2.26%**. The finisher checks improvement, CV below 10%, and extreme
coverage ratio below 1.35. Grass height remains approximately 4.18–6.05 native
pixels. These checks establish a more consistent candidate, not in-game acceptance.

Visual comparison inspected: full field has scattered clumps without the former
regular root rows; dry colour is retained. Author review remains pending.

## Reproduce

```text
blender -b --factory-startup -P tools/custom_grass_scatter_r6.py -- --type earth --ss 4 --samples 24
python tools/finish_grass_scatter_r6.py
```

Ignored `work/custom_grass_scatter_r6/`: 152 sprites, grass-only passes,
recipe/checks/source hashes and `irregular_scatter_comparison.png`.
Downloads: `Byzantine Irregular Dry Grass R6`.

Comparison is R5 left/R6 right. Top fields use native-sized sprites; bottom
details are equally sized original 4x Cycles renders. No game/production files
changed. Still pending: author review, Earth-and-Stones, terrain joins, eventual
installation and in-game acceptance. Source licences remain in CREDITS.md.
