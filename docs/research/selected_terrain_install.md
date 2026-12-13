# Selected terrain and olive colours — 0.2.4 recipe

The author's 2026-10-03 "Install for a real preview" direction authorizes the local
installation of the reviewed R7 grasses, R6 rough ground/olives and R7 trees.
The 0.2.3 terrain choices remain the same; their tone is refined. This supersedes the
earlier research-only / native-copy-only status. No native artwork is committed
to this repository or published with it. Extracted and packaged pixels remain in
ignored `work/` and `build/`, then in the local game plugin folder.

## Selected choices (actual installation: `runtime/installed.json`)

| Existing editor brush | Byzantine appearance | Source → target |
|---|---|---|
| Thin/light Scrub | Warmer pale straw grass, R7 desaturation/contrast | SH1 macro 761–912 → SHCDE macro 761–912 |
| Thick Scrub | Brighter golden grass, R7 desaturation/contrast | SH1 macro 609–760 → SHCDE macro 1193–1344 |
| Oasis Grass | Full green grass | SH1 macro 305–456 → SHCDE macro 457–608 |
| Driven Sand | Rough brown/rocky earth, 30% mean brightness lift | Native SHCDE macro 1497–1648 → 609–760 |
| Rocks | Grey SH1-style rock formations | See below |
| Raised rock faces | Grey SH1 cliff faces | SH1 cliff 1–32 → SHCDE cliff 1–32 |
| Olive trees | Darker than native; about 15% brighter than 0.2.3 | RGB gains 0.628 / 0.660 / 0.644 |

Earth and Earth+Stones retain their existing custom dry ground. Quarry deposits,
iron, water-like cliff strips 33–64 and mismatched cliff frame 65 stay native.
The six forest_r7 trees retain R3 shapes/materials, including 30% larger pines,
with the approved brighter, more directional light rig across all lifecycle states.
The separate foliage_r4b material proposal is not used.

### Rock coverage

- Target rock 1–64: verified native grey crags from `tile_land3`, with explicit
  source mappings in `art/terrain/rocks_selection.json`.
- Target rock 65–544: local SH1 `tile_rocks8` imports, preserving source sizes,
  ground pivots and pixel scale. Many heights differ from the Crusader targets.
- Target rock 545–740: Crusader-only large formations retain all their original
  geometry and alpha. Their RGB is adjusted using the ratio of mean opaque rock
  colour in the 480 shared SH1/Crusader source frames. Current per-channel gains:
  0.87026224 / 1.04225312 / 1.37459332. These are recoloured Crusader formations,
  **not** SH1 model/shape imports. They need visual review beside the SH1 rocks.

The complete supplemental table has 1,380 entries: 608 macro, 740 rock and 32
cliff frames. Of those, 64 reuse native textures, while 1,316 use local PNGs.
The 152 rough-ground frames now require PNGs for their approved tone curve;
0.2.3 instead used native texture references for those frames.
The table replaces 456 earlier custom grass mappings, leaving **1,684 distinct
ground/cliff mappings** in the runtime. No gameplay IDs or ground flags change.

## Reproduce

Use Python with Pillow, NumPy and UnityPy (the local dependency lookup is in the
script). With both games installed at the paths in the extractor:

```powershell
python tools/research_legacy_terrain.py crusader --all-height-frames
python tools/research_legacy_terrain.py stronghold --all-height-frames
python tools/preview_landscape_tone_r6.py
python tools/preview_grass_contrast_r7.py
python tools/package_selected_terrain.py --tone approved_r7
./runtime/install.ps1 -Art real
./runtime/test-trees-headless.ps1 -Scope Art
```

Do not run the installation or headless check over an existing game. Both refuse
that situation. The launcher uses Unity batch mode, hides its own process and
never launches Steam via `-applaunch` or operates the desktop. It removes only
its own temporary AppID file and stops only its own process.

`build/themes/byzantine/terrain/manifest.json` records source pixel hashes,
geometry, native references, LUTs and every packaged file hash. The installer
checks those hashes, backs up its own previous folder and records exact installed
identities in `runtime/installed.json`.

The packager verifies approved R7 grass file hashes, exact rough-ground pixels
against the R6 preview, and unchanged alpha/source geometry. The olive atlas
keeps full native UVs. Tone equations and reviewed values are archived under
`art/terrain/review/tone_r6/` and `art/terrain/review/contrast_r7/`.
Forest scene creation/export is a separate step documented in
`art/trees/FOREST_PIPELINE.md`; finish it before installation. A terrain-only
rebuild must not be mistaken for a completed tree update.

## Runtime design and checks

- `TerrainArt` creates a separate Sprite for every target. Native texture reuse
  therefore remains reversible even when several targets share one source.
- Imported sprites retain source rectangles and pivots. Atlas packing checks
  every width and height and rejects any scaling.
- `TileSwap` handles GM55/15 macro land and GM56 rocks. A second hook handles
  `getChevronImage` for cliff faces. `ThemeApplier` refreshes cached ground,
  construction restoration sprites and cliff images on theme changes.
- `OliveArt` uses a duplicate of the **full** 4096×8192 native tree atlas. This
  preserves UV coordinates for the native foliage mask; packing isolated olives
  into an unrelated atlas would misalign that mask. Only the 148 GM31 sprites use
  this duplicate. Their original material, palette and transparency stay intact.
- Tree hooks cover Org, Fly, Pixie and standalone body/editor ghost draws.
  Native source arrays and shared materials/textures are never mutated.
- Existing map metadata and load-reset hooks remain in charge of map isolation.
  The art choices do not introduce elevation rules, new brushes, fertility,
  collision, resource amounts or pathfinding changes.

The `-Scope Art` audit exercises actual managed draw hooks for all 1,380 entries,
their geometry and reverse mappings; it exercises all 148 olive frames through
the body hook and checks palette/material/opacity, UVs, restoration and untouched
global sprites. It also loads the 3,552 packaged forest frames. It does **not** establish
native brush placement, connected terrain quality, woodcutter behaviour or map
save/reload. See `runtime/READINESS.md` for the result of the actual installed run.

## In-game review

1. Use an editor map with Theme: Byzantine. Paint thin Scrub, Thick Scrub, Oasis
   Grass and Driven Sand beside one another.
2. Paint all available rock brush sizes and raised rock edges. Rotate all four
   directions; inspect large formations, tile joins and ground contact.
3. Place olives and check intact/cut tree brightness alongside the pines/cypresses.
4. Toggle Desert and back; original sand, sandstone, palms and bright olives must
   return in Desert. Save/reopen the Byzantine map, then load an unrelated stock
   map to check isolation. These are the user's final visual checks.
