# Wider grass spacing — R7, 2026-10-04

State: PROPOSED, not installed. **Author approved the spacing preview on
2026-10-04: "I like it"**, against candidate commit `cb05f10`. Preserve R7 as
the visual baseline for the remaining terrain work. This is preview approval;
installation and in-game acceptance are still pending.

Request: "They're a little to densely packed, spread ou thte grass."

R6 remains intact. This candidate retains its short dry brown source meshes,
materials, flat ground, camera, native sizes and pivots. No painted grass cover,
nonuniform blade reshaping, raised ground or grid placement is introduced.

## Scatter change

Each tile now has 10 clumps instead of 16 (37.5% fewer). Every tile gets the same
fixed mix: seven Grass Medium 01 objects (large a/b, mid a/b/c, small a/b) and
three Grass Medium 02 objects (a/b/c). Positions, rotations and order vary.
Uniform scale variation remains 0.97–1.03 around the R5 short normalization.

Best-of-20 continuous random candidate sampling maximizes root separation,
including earlier adjacent tiles in each macro. Complete source bounds must
fit the tile and sprite; no snapping or boundary clamping. The fixed source mix
keeps coverage similar between tiles despite their different arrangements.

## Verification and review

All 152 Earth frames rendered, with 1,520 grass instances. All ground meshes
remain four vertices at Z=0. Native dimensions, pivots and opaque tile diamonds
pass the inherited checks. Render input hashes are checked before finishing.

Grass-only alpha-weighted coverage averages **9.51%**, down from R6's 14.07%
(about 32% less visible coverage). Range: **9.03–10.18%**; coefficient of variation:
**2.34%**. Height remains **4.18–6.05 native pixels**. The finisher requires at
least a 20% coverage reduction, CV below 10%, and max/min below 1.35.

The inspected comparison shows more open soil between the short dry clumps.
Left is R6, right is R7. Top fields use native sprites; bottom details use the
original 4x Cycles renders at identical scale. The author approved this comparison;
in-game acceptance remains pending. Preserve `work/custom_grass_sparse_r7/`
and its comparison as the evidence for this approval.

## Reproduce

```text
blender -b --factory-startup -P tools/custom_grass_sparse_r7.py -- --type earth --ss 4 --samples 24
python tools/finish_grass_sparse_r7.py
```

Ignored outputs: `work/custom_grass_sparse_r7/` (152 sprites, grass-only passes,
recipe, checks, source hashes, `sparse_grass_comparison.png`). A review copy is
in Downloads, `Byzantine Sparse Dry Grass R7`.

No production/game files changed. Earth-and-Stones, transitions, installation
and in-game acceptance remain pending. Existing source licensing: CREDITS.md.
