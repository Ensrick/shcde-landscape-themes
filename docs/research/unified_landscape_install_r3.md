# Unified landscape placements — installed 2026-10-07

**INSTALLED, author in-game QA pending.** LandscapeThemes0.4.0 built from
`a5d32c987b2bc637f8c26225c7e0023e188d791b` using a committed export.
Authority: `runtime/out/unified-palettes-r3-installed.json`.
Rollback: `backups/unified-palettes-20261007-165846/plugins/LandscapeThemes`.

The author explicitly rejected the earlier tree-only system and map-wide ground
toggle. Those controls are removed in this version. One Landscape dropdown picks
the appearance of terrain and objects/buildings placed next. Switching it does
not edit legacy map defaults, explicit placement records or their revision.
Existing Desert and Greek variants stay alongside each other on the same map.
Native recruitment/art-menu text and icons are a later request.

Tests: clean net481 build,28 persistence/playback cases,16 checks against installed
assembly metadata,22 shipped-byte cell-kernel emulator cases. The emulator found
the zero-property surface-write path that bypasses native refresh; the additional
observer is after its rejection checks. It covers grass/oasis/sand/stone and
same-type repaint, while blocked cells never acquire a palette record. The native
footprint iterator remains authoritative, including mirrored calls. No guessed
square footprints or terrain-value-only diff is used.

Only `LandscapeThemes.dll` and `info.json` changed. All2,812 remaining installed
files are byte-identical, including approved oak, pines, cypresses, olives,
terrain and hovels. The1,152 other-plugin stat records are unchanged; the installer
touched none of them. No desktop input, Steam action or game launch occurred.

Review in-game: place a Byzantine terrain patch/tree/hovel, switch Desert without
placing anything and check that the existing map remains unchanged. Place Desert
counterparts next to them. Repaint a small grass area with its same brush under
the other palette; only the actual footprint should change. Check rotation,
height/banks, delete/replant, editor save/reload and Skirmish. These checks are
pending, not inferred from the offline tests.

Do not redeploy the held canonical map-global `runtime/src` over this capsule.
Retain G/T/B appearance routing when updating art or adding new palettes. Read
`runtime/releases/mixed_palettes_r3/README.md` for the current method and limits.
