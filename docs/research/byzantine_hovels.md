# Byzantine hovel installation

The user approved R4 roofs 1–3 and requested installation after viewing all seven
houses on the actual tileset. Use R4 houses 1–3 and R3 houses 4–7 from the sibling
`byzantine-building-preview` project. Keep those source images immutable.

Run `tools/package_byzantine_hovels.py` with Python, Pillow and NumPy. It creates
seven 4×4 sets, 112 private GM7 frames, in `build/themes/byzantine/buildings`.
The exact native IDs are 765–828 and 1192–1239. Other buildings are not mapped.
All buildings are uniformly sized to the 256-pixel footprint width used in the
approved offline layout, preserving individual aspect ratios. Alpha is retained.

Tile ownership starts from each native adobe building's per-pixel surface mask.
New silhouette pixels use a front-column fallback within that footprint. Each
pixel has exactly one owner, avoiding alpha overlap. Empty pieces remain valid
transparent sprites. Crops may expand above or below the native rectangle; their
pivots compensate so the tile's world anchor stays fixed. The package checks
every visible RGBA pixel and all alpha against the reassembled house.
Review images and results are in `work/hovels_install`.

The `ThemeArt.Buildings` table appends private sprites to the existing reversible
terrain map. `TileSwap` now admits GM7 to that same hook; only listed hovel sprites
match. Existing cached tiles and `constructionOrigImage` are remapped on theme
switch. Global `spriteLoader` entries are never changed. Native building type,
capacity, cost, recruitment/placement, construction overlays, fire and ruins stay
native. Custom building damage/construction artwork is not included in this pass.

Version 0.2.6 adds these houses and includes 0.2.5's staged slope/cliff correction.
`runtime/install.ps1 -Art real` validates all house IDs and resource hashes, backs
up the previous plugin and copies only this plugin. It refuses a running game.
`runtime/test-trees-headless.ps1 -Scope Art` verifies all 112 house pieces through
the real draw hook, new sprite geometry, reversible mappings, unchanged global
sprites and one unrelated GM7 building, alongside the terrain/forest checks.

In-game QA remains necessary for: all seven designs; units walking around and
behind roofs; adjacent buildings; editor placement; completed hovels in a
Byzantine skirmish; save/reload and switching the same map back to Desert.
The native surface-mask fallback is a first implementation, not a claim that
every possible unit/building overlap has been visually accepted.
