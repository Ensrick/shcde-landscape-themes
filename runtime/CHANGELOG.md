# Landscape themes plugin - changelog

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
