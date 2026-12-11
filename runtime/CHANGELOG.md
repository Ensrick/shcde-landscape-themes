# Landscape themes plugin - changelog

## 0.2.6 — 2026-10-03: Byzantine houses

- Adds all seven reviewed hovel designs (112 native tile pieces) to the per-map
  Byzantine theme. R4 roofs 1–3; R3 houses 4–7. Preserves gameplay and native
  construction/fire/ruins; other buildings and Desert maps retain their art.
- Packages source provenance, hashes and pixel-exact reassembly checks. Extends
  installer and managed Art audit for house coverage, pivots and reversible hooks.
- Includes the staged 0.2.5 slope and cliff-32 fixes. Deployment and headless
  results are recorded in installed.json and READINESS.md.
- Installed: 3,248 files hash-verified; 1,273 unrelated plugin/config fingerprints
  unchanged. Windowless managed Art audit PASS, exit 0, in
  `out/tree-audit-20261003-235435`; visual placement/overlap review remains.

## 0.2.5 — staged, 2026-10-03: slopes and blue cliff correction

- Adds per-map SH1 DE replacements for all 512 slope-top and 512 raised-terrain
  side frames, preserving source crop/pivot and the shared native base anchor.
- Fixes a bad SH1 import: cliff 32 is a 64×46 blue placeholder. Retains Crusader's
  full 64×334 cliff silhouette and uses a documented neighbouring-bank colour grade.
- Extends validation and the managed Art audit for height hooks and complete
  cliff-32 geometry. Compilation and offline asset checks pass; no live/headless
  game audit or deployment yet. See READINESS.md for actual installed state.
- Existing grass colours, rocky ground, tree lighting and olives are unchanged.

## 0.2.4 — 2026-10-03, reviewed landscape brightness and contrast

- Carries the approved R7 light rig through every frame of all six trees: four
  growth stages, four views, wind, falling, progressive harvesting and helpers.
  Retains R3 geometry/materials, including 30% larger pines. No sprite LUT is used
  on these 3D trees. Stage-local area fills prevent the multi-age export layout
  from changing the reviewed illumination.
- Thin Scrub becomes more straw-yellow; Thick Scrub receives the approved
  brightness lift. Both use R7's modest desaturation and additional contrast.
- Rough/rocky Driven Sand receives the approved 30% brightness lift. All 148
  olive frames are about 15% brighter than 0.2.3's darker treatment. Full green
  Oasis, grey rock formations, cliffs and native gameplay are unchanged.
- Packages the exact reviewed terrain recipe and records its round in the
  installation manifest. Existing map isolation and reversible hooks are retained.
- See READINESS.md and installed.json for actual deployment/test state; this
  changelog alone does not establish an installed or validated build.
- Installed at 21:34 local: 2,110 files hash-verified, 1,272 other plugin/config
  fingerprints unchanged, prior 0.2.3 package backed up. Windowless managed Art
  audit passed (`out/tree-audit-20261003-213431/result.txt`, exit 0). Visual map,
  woodcutter and save/reload review remains separate from that asset check.

## 0.2.3 — 2026-10-03, selected terrain and darker olives

- Installs reviewed SH1 pale straw, golden and full green grass; reuses retained
  native rough earth for Driven Sand. Preserves source pivots and heights.
- Adds complete grey rock brush coverage and SH1 cliff faces 1–32. Rock 1–64 uses
  native grey crags; 65–544 imports local SH1 frames; Crusader-only 545–740 keeps
  native shapes with a documented grey palette adjustment.
- Adds reversible rock/cliff hooks and cached cliff refresh. Private sprite
  tables preserve native global assets and existing per-map theme persistence.
- Applies the approved darker olive LUT to all 148 native frames, retaining
  original atlas UVs, foliage masks/palettes, geometry and alpha. Forest_r3 stays.
- Adds local packaging/provenance and a focused windowless managed draw audit
  (`-Scope Art`). See READINESS.md for the actual installed test result and
  docs/research/selected_terrain_install.md for reproduction and visual QA.

## 2026-10-03 — forest_r3 art update, runtime remains 0.2.2

- All three pine shapes are 30% larger in every growth, wind, fall, harvest and
  helper state. The cypresses keep their previous sizes.
- All six trees use richer/brighter leaf materials and mild textured reflections.
  This is authored on the 3D materials and rerendered, with source textures intact.
- Complete fresh export: 24 atlases / 3,552 anchored frames. Geometry, crop margins,
  pivots, frame coverage and exact packing all passed. R2 scenes remain preserved.
- Installed at 16:14 local, with verified hashes and a backup of the prior package.
  `installed.json` now identifies the tree render round explicitly. See
  READINESS.md for the current windowless test result and remaining human QA.
- Current windowless regression failed after loading all 3,552 frames: no native
  tree draw packets arrived. This does not establish an art fault or a runtime
  PASS; logs and the unresolved check are retained in READINESS.md.

## 0.2.2 — 2026-10-02, per-map theme isolation

- Clears the previous map's choice before editor-map, saved-file, map-to-play,
  and fresh-editor-map initialization. Embedded metadata then supplies this map's
  own choice; an unmarked map defaults to Desert. No reset at post-load/game-start
  that would erase a valid Byzantine map's setting.
- Ground and tree refreshes track a state revision, including a false/true load
  cycle within one Unity frame. This reactivates the correct ground table even
  when successive maps use the same theme.
- Adds `test-trees-headless.ps1 -Scope Theme` to check fresh, legacy unmarked,
  Byzantine and explicit Desert maps through native loading paths. Actual test
  outcome is in READINESS.md; compilation alone is not a passing test.
- Tree material revisions are previews only (`art/trees/review/foliage_r3`);
  installed art remains `forest_r2`.
- Final windowless theme/ground/tree regression passed at 19:48 local:
  `out/tree-audit-20261002-194556/result.txt`. The test waits for native drawing
  with a bounded timeout instead of assuming fixed-delay rendering is complete.

## 0.2.1 — unreleased audit expansion, carried into 0.2.2

- Extends the opt-in windowless audit with a native map save/reload, fresh-map
  isolation, native axe-damage/fall/resource-depletion calls for all six shapes,
  and native juvenile growth transitions. The extended audit is compiled but has
  **not run yet**. It is not evidence of a passing lifecycle test.
- Resolves test tree identity by checking map coordinates against the native
  vegetation array before converting between API IDs and native slots.
- Saves only a new `Byzantine-Forest-QA.map` inside its timestamped workspace
  output folder. No existing user map is overwritten. Native worker pathfinding
  remains a separate visual gameplay review.
- These native harvesting/growth checks are separate from the theme regression.

## 0.2.0 - 2026-10-02

- Byzantine theme replaces two palm graphic groups with three pine and three
  cypress shapes. Four growth sizes, wind, falls, progressive harvesting and helper
  frames: 3,552 sprites across four map rotations.
- Wind displacement increased 1.9× over the reviewed forest pass, with continuous
  crown response and fixed roots. Native normal/gust timing is retained.
- Private theme atlases preserve global native sprite arrays. Shape selection is
  stable by map position. Desert restores original tree sprites/materials;
  olives, date palms and shrubs remain stock.
- Plain materials preserve rendered colours. Native foliage palette conversion is
  not enabled. No new ground-shadow system is added.
- Installer backs up the previous plugin and verifies copied files. Windowless
  disposable-map audit is available; see TEST.md for its limits and visual QA.

## 0.1.1 - 2026-09-27

- Real Byzantine art for Earth, Earth and Stones, Scrub, Thick Scrub, Oasis Grass (760 frames),
  installed from `build/themes/byzantine/` instead of the debug frames. No code change.

## 0.1.0 - 2026-09-27 (proof of concept, not tested in game)

- Map Editor button "Theme: Desert" / "Theme: Byzantine" (code-built Noesis button on
  HUD_Main.LayoutRoot, shown on every editor tab; each tab change is logged so it can later be
  limited to the landscape tab).
- Byzantine theme swaps every `tile_land_macros` frame listed in the theme manifest: postfix on
  `SpriteMapping.setGenericBuildingTileGraphic` for newly drawn tiles, plus a repaint of every
  cached tile sprite and `TilemapManager.triggerTMFullRefresh()` on each switch. Toggling back
  restores the stock sprites. Theme sprites keep the stock size, pivot, pixels per unit and name.
- Per-map persistence through the Script Extender's `ModSaveDataAPI` (key `LandscapeThemes`): saved in
  editor maps and save games, re-read when the map is played; maps without data and every unload reset
  to Desert.
- Installer (`install.ps1`) prefers real art from `build/themes/byzantine/`, else debug frames from
  `tools/make_debug_frames.py` (flat diamonds with the frame id, no stock pixels); reversible with
  `rollback.ps1` (moves, never deletes; backups in `runtime/backups/`).
