# Slopes and the blue cliff placeholder — 2026-10-03

## Confirmed source defect

The 0.2.4 terrain import copied SH1 DE `tile_cliffs` 1–32 wholesale.
Frame 32 is **64×46 and bright blue**, whereas Crusader DE's actual frame 32
is a **64×334 sandstone cliff face**. This imported diagnostic/placeholder
art matches the reported blue patches and also lacks most of the cliff height.
The earlier Art audit only tested the geometry declared by the imported source;
it did not establish that every imported image was appropriate cliff artwork.

0.2.5 stages SH1 cliffs 1–31 and retains Crusader's complete frame 32, grading
its RGB to the neighbouring cliff bank's SH1/Crusader colour relationship.
Alpha, full dimensions and native pivot are preserved. The fallback is explicit
in the manifest, and `tools/check_height_terrain.py` rejects blue cliff pixels
and verifies the full-size fallback. The managed Art audit now also requires
frame 32 to have the original game's full geometry. This is a targeted correction,
not evidence that all height artwork or editor overlays are now visually correct.

There is a separate native editor marking path: `gameTile.setTileColour` uses
blue for `floatColour` 57 and pale blue for 63. Do not disable it to fix the asset.
Whether any additional blue marks are editor overlays needs author feedback.

## Slopes and raised terrain sides

0.2.4 only supported macro flat ground, rocks and the first cliff-face set.
SH1 DE contains **512 `tile_land8` slope tops (GM 2)** and **512 `tile_chevrons`
raised-terrain sides (GM 3)**. Neither had been included. The 0.2.5 package
imports all 1,024 frames locally, with their original artwork and source pivots.
GM 2 is drawn through `setGenericBuildingTileGraphic`; GM 3 uses
`getChevronImage`. Both mappings are private, reversible, and per-map.

The grass slope top images have different crop heights from the desert images,
but all 1,024 width/PPU/base anchors match. Keep the source rect and pivot, rather
than stretching grass into the desert crop. The terrain table grows from 1,380
to 2,404 entries; the total reversible mapping is expected to grow to 2,708.

## Verification and deployment

- Compile Release with warnings as errors.
- Run `tools/package_selected_terrain.py`, then `tools/check_height_terrain.py`.
- Offline outputs: `work/height_terrain_r8/checks.json` and `height_comparison.png`.
- The windowless managed Art audit is extended, but must not be run over an
  existing user game. A compile/offline PASS is not a live acceptance result.
- Install only with the game closed using `runtime/install.ps1`; preserve the
  existing backup and isolation checks. Check READINESS.md for actual state.

Unchanged: the approved rocky ground, tree lighting, olives and grass colour
recipes. Grass-to-grass joins still need a separate harmonization pass. The user
deferred the custom-tile overhaul; do not describe these height fixes as that work.
