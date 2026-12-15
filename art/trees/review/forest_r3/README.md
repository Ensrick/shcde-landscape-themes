# Six-tree lifecycle review

All three downloaded pine shapes and all three cypress shapes have four growth
stages, stronger wind, cut/fall actions and the native progressive harvest states.
The previous approved Pine 02 files are preserved. This page verifies art exports;
see the runtime installation record for the actual deployment state.

**R3, 2026-10-03:** all three pines are 30% larger in every state; cypress
size is unchanged. All six use the brighter, richer leaf material with mild
textured reflections. All frames were freshly rendered.

![All six at the same scale](all_six_trees.png)

| Tree | Four ages × four views | Wind | Cut-down | Harvesting |
|---|---|---|---|---|
| pine01 | [Growth](pine01/growth.png) | [Wind](pine01/wind_normal.gif) · [Gust](pine01/wind_gust.gif) | [Fall](pine01/fall.gif) | [Harvest](pine01/harvest.gif) · [Nine mature states](pine01/harvest_states.png) |
| pine02 | [Growth](pine02/growth.png) | [Wind](pine02/wind_normal.gif) · [Gust](pine02/wind_gust.gif) | [Fall](pine02/fall.gif) | [Harvest](pine02/harvest.gif) · [Nine mature states](pine02/harvest_states.png) |
| pine03 | [Growth](pine03/growth.png) | [Wind](pine03/wind_normal.gif) · [Gust](pine03/wind_gust.gif) | [Fall](pine03/fall.gif) | [Harvest](pine03/harvest.gif) · [Nine mature states](pine03/harvest_states.png) |
| cypress01 | [Growth](cypress01/growth.png) | [Wind](cypress01/wind_normal.gif) · [Gust](cypress01/wind_gust.gif) | [Fall](cypress01/fall.gif) | [Harvest](cypress01/harvest.gif) · [Nine mature states](cypress01/harvest_states.png) |
| cypress02 | [Growth](cypress02/growth.png) | [Wind](cypress02/wind_normal.gif) · [Gust](cypress02/wind_gust.gif) | [Fall](cypress02/fall.gif) | [Harvest](cypress02/harvest.gif) · [Nine mature states](cypress02/harvest_states.png) |
| cypress03 | [Growth](cypress03/growth.png) | [Wind](cypress03/wind_normal.gif) · [Gust](cypress03/wind_gust.gif) | [Fall](cypress03/fall.gif) | [Harvest](cypress03/harvest.gif) · [Nine mature states](cypress03/harvest_states.png) |

Each shape has four staged 148-frame atlases, one per viewing angle: **3,552
anchored sprites total**. The exported state layout is 100 standing/wind frames,
30 fall frames, 16 felled/harvest frames, and two exceptional helpers per view.
The harvest allocation is 9 mature, 4 medium, 2 young and 1 sapling state.

The atlas checks verify complete IDs, crop margins, ground pivots and pixel-exact
packing. Saved-scene checks cover all wind/fall poses, fixed roots/stumps and ground
contact. GIF timing is illustrative; native pose counts are used for export.

The foliage coverage is rendered from material labels on the model. Native palette
mask conversion is unverified, so candidate atlases explicitly use Plain materials.
The theme loader routes the four views using map rotation and keeps shape selection
stable using logical map coordinates. No global tree overrides are installed.
Native tree sprites have no baked ground shadows; these preserve that convention.
Visual woodcutter and save/load playthrough remain user QA.

[Reproduction guide](../../FOREST_PIPELINE.md) · [Completion checks](completion_checks.json)
