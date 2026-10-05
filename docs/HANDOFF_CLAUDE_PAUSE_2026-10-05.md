# Claude hand-off: landscape and seven houses, 2026-10-05

**Installation completed:** 613 art files hash-verified from commit `25be738`.
All 1,351 other-plugin/config fingerprints are unchanged; the plugin DLL is
unchanged. Backup: `runtime/backups/20261005-005820-pause-art` (from repo root).
No game launch. The author still needs to review this checkpoint in game.

The author paused refinement because usage is nearly exhausted and requested
installation of the current work, including provisional results. Resume only
when the author asks. Do not launch the game or control the desktop.

## Installed checkpoint and evidence

The base plugin remains LandscapeThemes **0.2.6**. This is an **art-only**
checkpoint named **pause-review-2026-10-05**, with no DLL or version change.
Read `../runtime/art-installed-2026-10-05.json` for actual installation outcome,
source commit, hashes and rollback; the older `installed.json` describes the
underlying 0.2.6 installation and does not include this patch. No in-game
acceptance is claimed. If the new receipt is absent, installation did not finish.

Generated local inputs/evidence: `../work/pause_review_2026_10_05/` contains
`patch_manifest.json`, `checks.json`, seven backed/assembled houses,
`installed_houses.png`, and the patch subdirectories. The packager is
`../tools/package_pause_review_2026_10_05.py`; installer/rollback is
`../runtime/install-pause-art-2026-10-05.ps1`. Pass `--game` to the Python
script and `-GamePath` to PowerShell. Generated art is ignored, not shipped.

The new packager uses unchanged installed terrain mappings as its baseline.
It was built from the pre-patch 0.2.6 files. To reproduce from scratch, restore
the pre-patch backup first: the installed expanded macro rects are not the
original geometry for the Oasis base palette stage.

## Houses, native variant order

Selected set remains **A03, C02, C03, C07, F04, F22, F19**; F17 was dropped.
F18 is an extra trial, never a substitution for F19.

All candidate artwork and scripts are in sibling
`../../byzantine-building-preview/hovels_nano_candidates_r1/`.

| Native variant / first GM7 frame | Candidate actually packaged | Status |
|---|---|---|
| 1 / 765 | A03_placement_r6/A03_house_only.png | Original artwork R6 placement; provisional. Latest AI courtyard edit has guides and is NOT this candidate |
| 2 / 781 | C02_rear_alignment_r10/C02_house_only.png | Preview approved: "Excellent! Finally. Next!" |
| 3 / 797 | C03_rear_alignment_r6/C03_house_only.png | Preview approved: "Wow, you're doing it correctly now! Next!" |
| 4 / 813 | C07_rear_alignment_r5/C07_house_only.png | "That one is good, next", then "After terrain fix"; opaque backing condition now fulfilled offline |
| 5 / 1192 | F04_rear_alignment_r5/F04_house_only.png | New original-art fit, unreviewed; width212, position75,201; stairs included in footing |
| 6 / 1208 | F22 original cutout at exact_footprints_r2 placement | Provisional, individual new fit review pending |
| 7 / 1224 | F19 original cutout at exact_footprints_r2 placement | Provisional, individual new fit review pending |

Every house has a full opaque 4x4 backing using the correct dusty sparse-brown
grass **Earth replacement**, not rocky Driven Sand, Thin Scrub or bright green
grass. `ground_backing_r1/opaque_dry_earth.png` fills 63 transparent native
edge pixels from their nearest original opaque terrain pixel. All **16,511**
mask pixels now have alpha255. No holes remain in any packaged footprint.
The existing C02/C03/C07 house placement and visible house art were preserved.
The patch's 112 native pieces reassemble to visible RGBA/alpha exactly.

Some pieces expand beyond width64 to retain original silhouette overhangs and
the inclusive right-edge ground pixel. Their pivots compensate this expansion,
so world positions stay unchanged. Installed TerrainArt supports variable rect
widths, but the OLD full installer currently insists hovel pieces are width64;
do not run it blindly on this package. Adjacent-house/unit occlusion remains
author QA, not proved by reassembly.

## Placement method and author requirements

- Preserve the original perspective. No affine warps or generated house edits.
  The author rejected generated C02 for warped perspective/roofs; never use
  C02_wall_fit_r7 or preceding generated C02 trials.
- Use actual foundation contact corners, not roofs, pots or silhouette bounds.
  Upper roofs/walls may project above the rear grid. Ground contacts may not.
- Uniform scale and translation only. Native footprint is fixed 4x4, 256x128
  projection. Draw guides AFTER composing; never let AI redraw the grid.
- Align rear/side foundations first. All unavoidable unused depth belongs in
  FRONT with Earth under it. Full opaque terrain under the ENTIRE building
  protects irregular foundation edges from black holes; this does not authorize
  large visible rear/side terrain aprons to disguise a placement mistake.
- One house/change at a time with preview approval. Then install on request and
  record in-game acceptance separately. F04 was next; then F22 and F19.
- The local HOUSE_REVIEW_STATUS_2026-10-05.md predates the pause installation;
  its "not installed" entries are historical, superseded by the new receipt.

## Grass checkpoint included

- All 152 approved short sparse custom Earth frames replace the old main Earth
  package. Their geometry remains the corresponding native rect size.
- Warmer/yellower Oasis R3 surface applies to all152 native Oasis frames.
- The completed macro blades are installed via the supplemental terrain table:
  Oasis R6 **64** frames / average6 clumps, Thick R7 **64** /4 clumps, Thin R7
  **64** /3 clumps, Earth R7 **64** /2 clumps. Expanded128x80 rects preserve
  ground anchors with adjusted pivots and retain the blades' entire silhouette.
- Supplemental entries increase from2404 to2468 because64 Earth macro mappings
  are added. Other rock, cliff, slope and olive mappings stay unchanged.
- This is partial terrain coverage: the remaining single/smaller macro sizes,
  Earth-and-Stones and mixed edge transitions do NOT have the new blade layer.
  Source recipes: grass_additions_r6 and grass_gradient_r7 under docs/research.
  Root continuous scatter is preserved within completed macro variants.

## Important unfinished requests: do not call them installed

1. **Dimmer trees:** author approved "The trees are good too" for
   palette_balance_r1: about6% dimmer Aleppo pine and15% dimmer cypress in two
   views. Only preview renders exist. Existing forest_r7 remains in game.
   Render all six shapes/all lifecycle frames using the approved light recipe,
   then package the3552 frames. Do not substitute an unexplained sprite LUT
   and claim it reproduces the 3D lighting. See palette_balance_r1.md,
   work/palette_balance_r1/trees/recipe.json and tree_checks.json.
2. **Grey/white walls/towers:** sibling byzantine-building-preview/castle_stone_r1
   contains an approved colour-direction PREVIEW only. No castle routing exists
   in installed LandscapeThemes. Generated tower sheets must NOT be sliced into
   native component arrays. Implement deterministic stone-only treatment on
   original native component sprites, preserve pivots/alpha/wood/shadows, add
   reversible per-map castle/wall hooks, verify damaged/construction states.
3. Latest **A03 AI courtyard wall revision** needs guide removal/correct native
   calibration before packaging. Preserve the generated original and the
   approved texture/shadow changes; do not claim this fallback is the final art.
4. Continue grass mixed joins and smaller sizes; user dislikes tiled density,
   rows, dark forest-green Oasis and overly tall/soft blades. Flat surfaces,
   visible sharp actual 3D grass; progressively sparser dry families.
5. Individual F04/F22/F19 visual review, edge matte/shadows and adjacent lots.
   House art installed for test includes the above provisional limitations.
6. Terrain height/slope and formerly blue cliff checks remain gameplay QA.
   Trees wind/fall/harvest and per-map persistence are preserved but not retested
   here. No native/game launch was performed for this checkpoint.

## Shared checkout caution

Read AGENTS.md and shared CONVENTIONS.md first. Many runtime files were already
dirty from earlier installed0.2.x work. This checkpoint does not rewrite/stage
them. New scripts/docs are committed separately; do not bulk-add existing work.
The legacy full installer expects2404 supplemental entries and width64 house
pieces and would overwrite this checkpoint; update its gates/provenance before
using it again. No Firefly-derived local pixels are public distributable assets.

## Author test list

Enable Byzantine theme, paint Oasis/Thick/Thin/Earth together and look for grass
height, density and joins. Place all seven hovel variants, especially C02/C03/C07
and provisional F04/F22/F19, wall-to-wall; inspect all footing edges for black
holes or gaps. Toggle Desert/back and check restoration. Save/reload a themed
map and load an unrelated stock map. Grey castle walls and dimmer trees are
still pending, so their absence is expected. Record issues per candidate ID.
