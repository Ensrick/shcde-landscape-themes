# Landscape review readiness — 2026-10-03

## Current installation: 0.2.6 houses — installed, managed audit PASS

**2026-10-04 visual feedback:** house perspective/fit rejected in-game. The audit
below verifies technical routing and assets, not artistic/perspective acceptance.
44 exact Nano Banana source crops are ready for selecting seven replacements in
`../../byzantine-building-preview/hovels_nano_candidates_r1` (sibling repository).
Current installed house art remains 0.2.6 until a replacement set is chosen.

Seven reviewed Byzantine houses are packaged as 112 GM7 tiles. Source-visible
RGBA and alpha reassemble exactly; Release build has 0 warnings and 0 errors.
Per-map reversible routing, installer coverage/hash checks and the managed Art
audit are extended for houses. This installation includes the height fixes below.
The initial attempt stopped because another chat had a windowless naval test
running. After that test exited, installation completed: **3,248 files hash-checked**
and **1,273 other plugin/config fingerprints unchanged**. Prior 0.2.4 backup:
`backups/20261003-235312-install/plugins/LandscapeThemes`.
**PASS:** `out/tree-audit-20261003-235435/result.txt`, owned process exit 0.
Checks all 112 house pieces and 2,404 selected terrain entries through actual
draw hooks, 2,820 reversible mappings, package dimensions/pivots, unchanged
global source sprites, one unrelated GM7 building, Desert restoration, all 148
olive frames and 3,552 forest frames. The audit exited and removed its temporary
AppID file. No interactive launch or desktop control was used.
User visual acceptance remains pending: seams, house scale, unit/building overlap,
normal placement, construction/fire/ruins and saved-map/skirmish appearance.
See `../docs/research/byzantine_hovels.md` and `../work/hovels_install/checks.json`.

## Height-art correction included in 0.2.6 (previous 0.2.5 staging notes)

These height changes were staged as 0.2.5 and are now installed with 0.2.6:
512 SH1 DE slope-top frames and 512 raised-terrain side frames
are now mapped, with source artwork and correct base pivots preserved. The blue
SH1 cliff-32 placeholder is excluded; the full native 64×334 cliff is retained
and graded to the neighbouring cliff-bank colours.

Offline PASS: `../work/height_terrain_r8/checks.json` verifies 2,404 entries,
2,342 payload hashes, all 1,024 height pixels/base anchors, full cliff-32 geometry
and unchanged alpha, and no blue placeholder pixels in the staged cliff set.
Release compilation: 0 warnings, 0 errors. No separate 0.2.5 audit was run;
the expanded 0.2.6 audit includes these height mappings and new houses.

See `../docs/research/height_surfaces_r8.md`. On the next installation, review
all four map orientations on gentle slopes and steep cliff edges, especially the
formerly blue patches. Switch Desert/back and confirm original slope art returns.
Existing ground colour recipes, approved rocky earth, trees and olives are retained.
Grass palette/transition harmonization remains separate pending work.

## Previous installation: 0.2.4 (historical evidence)

**LandscapeThemes 0.2.4**, previously installed at **21:34 local**, with the reviewed
`forest_r7` trees and `approved_r7` terrain package. These changes are in the game
folder, not just preview/staging files:

- Thin Scrub: warmer straw colour; Thick Scrub: the approved brightness lift.
  Both use R7's modest desaturation and stronger contrast.
- Rough/rocky Driven Sand: about 30% greater mean sprite brightness.
- All 148 olive frames: about 15% brighter than 0.2.3's darkened treatment,
  still darker than the original native artwork.
- All six tree shapes: approved brighter lighting with stronger foliage contrast,
  across every age, direction, wind, fall, harvest and helper frame. The R3
  shapes/materials remain unchanged, including the 30% larger pines.
- Full green Oasis, grey rock formations/cliffs, tree timing and gameplay stay as
  in 0.2.3. Per-map isolation remains in charge of where the theme is active.

**2,110 installed files were hash-verified.** Backup of 0.2.3:
`backups/20261003-213319-install/plugins/LandscapeThemes`.
All 1,272 other plugin/config file fingerprints were unchanged by installation.
Exact files/hashes are recorded in `installed.json`. Installed DLL SHA-256:
`DA74729E55A9F4769641FAFFEA49DB15F193B22D2A9FF618A38B6658FE7B85D1`.
Build: 0 warnings, 0 errors. No desktop or interactive game launch was used.

## Historical 0.2.4 verification

**PASS:** `out/tree-audit-20261003-213431/result.txt`, process exit code 0.
The windowless `-Scope Art` audit checked all 1,380 supplemental terrain entries
through actual managed ground/cliff hooks, source dimensions/pivots, 1,684
reversible mappings, all 148 olive body-hook frames with native materials/UVs/
opacity, Desert restoration, unchanged global sprites and all 3,552 forest frames.
Its owned process exited at 21:37:55; no desktop window was opened. The launcher
removed its temporary AppID file. No existing game process was stopped.

Offline export and packaging passed:

- All six source scenes preserved; saved R7 geometry and material checks passed.
- 24 complete atlases / 3,552 sprites, exact packing and no clipped cells.
- Every frame retains its R3 source pose, dimensions and ground pivot.
- Six production lighting comparisons stay within 1% of the approved R7 previews.
- Reviewed R7 grass hashes, pixel-exact R6 rough-ground output, source dimensions
  and alpha verified; full olive atlas UV layout retained.

Evidence: `../art/trees/review/forest_r7/completion_checks.json`,
`production_checks.json`, packaged manifests and `installed.json`.
The earlier 0.2.3 managed Art audit passed at
`out/tree-audit-20261003-191117/result.txt`; that result is historical.

## What to review in-game

1. Start normally after the headless check finishes. In the editor, choose
   **Theme: Byzantine**. Paint Thin Scrub, Thick Scrub, full green Oasis and
   rocky Driven Sand together. Review colour, brightness, clump detail and joins.
2. Place olives, pines and cypresses beside the ground. Check foliage highlights
   and darker internal detail in all four map views. Pine size is unchanged.
3. Watch wind/gusts and let woodcutters fell/harvest a pine and cypress. Check
   consistent shading, ground contact, progressively shortened logs and workers.
4. Toggle Desert/back, save/reopen the map, then load an unrelated stock map.
   Native sand, sandstone, bright olives and palms should return in Desert.

The managed Art check does not establish native brush placement, connected
terrain quality, worker behaviour or a save/reload playthrough. Those remain
visual gameplay review. Existing global sprites and native simulation are not
replaced by this art update.

Recipes: `../docs/research/selected_terrain_install.md` and
`../art/trees/FOREST_PIPELINE.md`. Sun-bleaching research is a **separate proposed
follow-up**, `../docs/research/sun_bleached_materials.md`; no new unreviewed bleach
mask was added to this installation. Native pixels are not published in Git.

## Earlier integration evidence and unresolved checks

Do not substitute today's managed Art PASS for a full native tree integration PASS.

- `out/tree-audit-20261003-161452/`: prior R3 run exited during startup with no
  result. Script Extender barracks errors were logged; cause of exit unestablished.
- `out/tree-audit-20261003-162114/result.txt`: prior 0.2.2/R3 **FAIL**. Loaded all
  3,552 sprites and created 48 native trees, but received zero native tree draw
  packets within 30 seconds. The author subsequently confirmed trees visible
  interactively. This fixture issue remains unresolved; assertions were not weakened.
- `out/tree-audit-20261002-173007/result.txt`: historical 0.2.0 PASS for tree routing,
  all map views, shape stability, alpha, editor ghosts and native array isolation.
- `out/tree-audit-20261002-193503/result.txt` and final
  `out/tree-audit-20261002-194556/result.txt`: historical 0.2.2 PASS for cached terrain,
  trees and per-file persistence (fresh, legacy, Byzantine, explicit Desert and
  native map-to-play/save-file entry points). Not a rerun with today's DLL.
- `out/tree-audit-20261002-194008/`: fixed-delay packet-wait failure before terrain
  assertions; later tests use a bounded wait for native packets.

The separate native axe/fall/resource-depletion/juvenile-growth probe remains
unrun. It does not cover worker pathfinding even when run. With the game closed,
`test-trees-headless.ps1 -Scope Trees` runs it; `-Scope Theme` runs map persistence;
`-Scope Art` runs today's focused asset/draw check. Never start over a live game.
