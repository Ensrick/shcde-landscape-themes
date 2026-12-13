# SHCDE landscape theme: how terrain/flora graphics are stored and drawn (2026-09-26)

Read-only research. Nothing launched, nothing installed, no game or repo file modified.
Scratch work (contact sheets, extraction script) in `scratchpad/theme/`.

Sources:
- Game install `C:\Program Files (x86)\Steam\steamapps\common\Stronghold Crusader Definitive Edition\` (dir listings).
- Game Assembly-CSharp decompile, `C:\Users\danjo\source\repos\crusader-de-fog-of-war\_decompiled\acs\` (abbrev. ACS).
- SHCDE-SE source at v2.10.4 (`shcde-script-extender`, HEAD `dc86a6b chore(release): 2.10.4`), paths below relative to `src/SHCDESE.BepInEx/`.
- Prior research: `crusader-de-moats/docs/RESEARCH.md`, `crusader-de-fog-of-war/docs/RESEARCH.md`.
- Sprite data read from `resources.assets` with UnityPy 1.25.3 (vendored in `ranger-sprite-prototype/.deps`, loaded with stub brotli/lz4 modules; script `scratchpad/theme/trees.py`).

Tags: [verified] = read in code/data; [unverified] = inference, needs an in-game check.

## 1. Asset containers

| Location | Content |
|---|---|
| `...\Stronghold Crusader Definitive Edition_Data\resources.assets` (115 MB) + `resources.assets.resS` (1.40 GB) | All game sprite atlases (Unity Texture2D + Sprite objects) [verified] |
| `..._Data\sharedassets1.assets` (917 MB), `globalgamemanagers.assets` (226 MB) | Scene/UI assets; NOT scanned for sprites |
| `..._Data\StreamingAssets\Maps\*.map` (257 files, 869 MB) | Maps (native format) |
| `..._Data\Plugins\x86_64\CrusaderDE.dll` (3.45 MB) | Native simulation engine (`[DllImport("CrusaderDE")]`, ACS `EngineInterface.cs:3691`; `DLL_RunTick` `:3837`) |
| `...\Assets\GUI\{Avatars,Images}\*.png`, `..._Data\Assets\GUI\Video\*.webm` | Loose UI art / videos only |

There are **no loose GM1/TGX files** in the DE install. Legacy GM file names survive only as Unity sprite names [verified].

Relevant atlases in `resources.assets` [verified, UnityPy]:
- `AllTileSprites` 8192x8192 (format 25 = BC7): every ground/tile group.
- `treeSprites` 4096x8192 (BC7) + `treeSprites_m` 1024x2048 mask: all trees/shrubs/cacti.

Terrain sprite groups (frame counts): `tile_land8` 512, `tile_land_macros` 1648, `tile_land_and_stones` 512, `tile_land3` 195, `tile_rocks8` 740, `tile_cliffs` 65, `tile_sea8` 1159, `tile_sea_new_01` 937, `tile_sea_shore` 816, `tile_farmland` 62, `tile_chevrons` 512, `tile_flatties` 46, `rock_chips` 32.
Flora groups: `Tree_Chestnut` 148, `Tree_Oak` 148, `tree_birch` 148, `tree_pine` 148, `tree_apple` 101, `tree_shrub1` 25, `tree_shrub2` 25, `tree_cactii` 17.

All terrain frames are single-tile sprites, 64 px wide, 32-78 px tall, 64 ppu (`crusader-de-moats/_extracted/sprites/*.json`). Big "macro" patterns are pre-cut into per-tile frames; the native engine chooses which frame goes on which tile [verified for size; macro selection logic is native, unverified in detail].

### What the stock art actually looks like (contact sheets in scratchpad/theme/)
- `tile_land8`: plain tan sand with baked-in height bumps (frame heights 34-40 px) (`land8.png`).
- `tile_land_macros`: the varied ground set. Contains dark marsh/wet tiles (low ids ~1-160, 1077-1186), **green grass / oasis grass (~464-612)**, straw/dry grass (~1346-1500), reeds (~1499-1528), rocky dark earth (~1535-1644), cracked dry earth and pebbly sand (rest) (`lmacros.png`, sampled every 8th frame, so ranges are approximate).
- `tile_land3` (GM_MISC_LAND): stone outcrops, stone/iron resource boulders, pitch, brick/stone floors, stakes (`land3.png`).
- **Trees: GM names are Stronghold 1 legacy, art is Crusader desert** (`trees_sheet.png`) [verified visually]:

| GM (enum id) | Sprite group | Actual art |
|---|---|---|
| GM_TREE_CHESTNUT (31) | `Tree_Chestnut` | pale olive/acacia-like broadleaf tree (the only non-palm tree) |
| GM_TREE_OAK (70) | `Tree_Oak` | tall date palm |
| GM_TREE_BIRCH (29) | `tree_birch` | short fan/coconut-type palm |
| GM_TREE_PINE (30) | `tree_pine` | slender palm |
| GM_TREE_APPLE (97) | `tree_apple` | fruit bush (white-flower / red-fruit growth stages) |
| GM_TREE_SHRUB1 (71) / SHRUB2 (72) | `tree_shrub1/2` | low bush / fern-like shrub |
| GM_TREE_CACTII (200) | `tree_cactii` | prickly pear + saguaro cacti |

Enum ids from ACS `Enums.cs:4127-4324`. SE's `VegetationType` still calls them Chestnut/Oak/Pine/Birch (`Interop/Enums/VegetationType.cs`).

## 2. Rendering path: native engine decides, Unity draws [verified]

1. Native `DLL_RunTick` fills a render buffer of 21 shorts per element (ACS `EngineInterface.cs:3837`, `:6783`).
2. `GameMap.processTestMap` (ACS `GameMap.cs:891+`) reads it. Element type 0 = ground tile: GM file `sourceMap[+3]`, image `[+4]`, light `[+6]` -> `SpriteMapping.setGenericBuildingTileGraphic(mapTile, file, image, light)` (`GameMap.cs:959`).
3. `setGenericBuildingTileGraphic` (ACS `SpriteMapping.cs:22-268`) normalises the id (strips baked light variants) and calls `spriteLoader.instance.GetGMSprite((Enums.GM)file, image)`, storing the result in `tile.tileImage`. Land cases: file 2 (GM_LAND) / 12 (GM_MISC_LAND) / 56 (GM_ROCKS) / 60 (GM_LAND_AND_STONES) direct lookup (`:214-226`), 15/55 (GM_MACRO_LAND) with light fixup (`:206-213`).
4. `gameTile.GetTileData` puts `tileImage` in one Unity Tilemap per screen row and tints it via `gameTile.setTileColour` (ACS `gameTile.cs:6-192`; row sorting `TilemapManager.cs:209`).
5. **Trees are not tiles**: element types 8/9 ("pixies") -> `GameMap.addUpdatePixie` (`GameMap.cs:1277-1294`) -> `SpriteMapping.SetBodySprite(renderer, file, image, colour, ...)` (`SpriteMapping.cs:295-306`), `getBodyImage` maps files 29/30/31/70/71/72/97/200 to `GetGMSprite(file, image-1)` (`:476-487`). Material = `Unlit/Foliage` shader with `treeSprites_m` as `_TeamMask` (`spriteLoader.cs:473-490`), tint colour = per-GM foliage colour table indexed by the native colour variant (`spriteLoader.cs:120-217`, `GetGMMaterial` `:639-668`).
6. Sprite registry: `spriteLoader.SpriteLoad` loads `Sprites/AllTiles/AllTileSprites`, `Sprites/treeSprites`, body/anim sheets (`spriteLoader.cs:246-264`) and `addGMFile(...)` builds `gmSprites[234][]` per GM id (`:264-459`, `:533-599`). **`GetGMSprite(gm, id)` (`:621`) is the single chokepoint for every ground and flora sprite.**

## 3. How maps record terrain

- Native per-tile grids (SE `Interop/GameTileManagerView.cs`, docs `docs/grid-analysis/native-grids.md`):
  - `TileType` byte flags: NoneOrDirt, Foliage, DirtAndStones, Elevation1/2, OasisGrass, BeachOrWaves, CoarseSand, ThickFoliage (`Interop/Enums/TileType.cs`). This is the semantic "what ground is this" layer, and the editor brush writes it (`EventAPI/MapEditor/BrushSetTileTypeEventArgs.cs`).
  - `gfx_layer` Int32 = packed file/image the engine derived; SE docs say ground/sea/river values are recomputed by the game (`native-grids.md:13-35`, `:64-67`). The doc's "Ground = 0x0073xxxx" does not match any land GM id (0x73 = 115 = GM_MAYPOLE_ANIMS), so its packing is [unverified].
  - Vegetation is a separate object list with `VegetationType` (`API/GameVegetationManagerAPI.cs`, `Interop/GameVegetation.cs`).
- Conclusion: the map stores **semantic** terrain (TileType + height + vegetation type); the native engine maps it to a `(GM file, image)` pair every tick; Unity maps that pair to a Sprite. A theme therefore needs **no map edits**: remap `(GM, image) -> Sprite` on the Unity side [verified for the Unity half; that saved maps never pin gfx ids is inference, unverified].

## 4. Hook points for a theme swap (ranked)

| # | Hook | Covers | Status |
|---|---|---|---|
| H1 | **Runtime swap of `spriteLoader.gmSprites[gm]` entries** (the array SE itself mutates, `API/GameAtlasManagerAPI.cs:150-260`), then `TilemapManager.instance.triggerTMFullRefresh()` (ACS `TilemapManager.cs:333`) | ground + trees, whole-group or per-frame | Zero native writes. Keep the vanilla arrays to revert. Trees (pixies) only re-read their sprite when the native engine re-sends that pixie [unverified]; may need a pass calling `SetBodySprite` on live pixies. |
| H2 | **Postfix `SpriteMapping.setGenericBuildingTileGraphic`** (MonoMod `Hook`), replace `tile.tileImage` by `(file,image)` lookup table | ground tiles, per-tile context (x/y, TileType flags) | **Proven in the user's own code**: `stronghold-static-preview/src/RuinSpriteSwap.cs:20-60` swaps GM_TILE_RUINS frames and carrier ground this way; `BuildingArtOverlay.cs:175-201` uses `triggerTMTileRefresh`. SE itself does NOT hook this method. |
| H3 | **Postfix `SpriteMapping.SetBodySprite`** | trees/shrubs/cacti per instance | Proven: `shcde-byzantine-mod/runtime/preview/src/SpriteSwap.cs:75-80,372+`. SE also hooks it (`ManagedHooks/SpriteMapping_Hooks.cs:14`, custom-material only), chains fine because both use trampolines. |
| H4 | Foliage tint tables `spriteLoader.gmColors[gm]` (private `oakFoliageColours` etc., `spriteLoader.cs:120-217`) | tree/shrub leaf colour via Foliage shader | Cheap recolour of stock trees (e.g. duller, greyer olive greens). Colour only, not shape. |
| H5 | `gameTile.setTileColour` (SE already detours it: `ManagedHooks/GameTile_Hooks.cs:13-15`) | global ground tint | Multiply-only: can darken/desaturate sand, cannot make it green. No public SE API for tile colour modifiers (fog-of-war RESEARCH H1 asks for one). |
| H6 | SE atlas overrides `Override/Atlas/<gm>/atlas.png+json` (any group in `_gmFileNameToEnum`, incl. all tree and land groups, `GameAtlasManagerAPI.cs:424-613`) | new ORIGINAL art per frame | Applied **once at sprite load** (`SpriteLoader_ILHooks.cs:34` -> `GameSpriteManagerAPI.ApplyRuntimeOverrides` -> `ApplyAll`); last registration wins per GM name (`:20,46`). No revert/runtime toggle API, so on its own it is a global texture pack, not a per-map switch. Useful as the art source that H1/H2 then select from. |

Recommended architecture: a BepInEx plugin holding N theme tables `{(GM, frame) -> Sprite}` built at load from (a) stock sprites (`spriteLoader.GetGMSprite`) for pure remaps and (b) original art atlases loaded with SE's `AtlasJsonParser`/`Sprite.Create`. Apply with H2 (ground) + H3 (flora), toggled at runtime, then `triggerTMFullRefresh`. Unity-side only, so lockstep-multiplayer safe per the fog-of-war rule (`crusader-de-fog-of-war/docs/RESEARCH.md` section 4), though each client would see its own theme.

Editor button: SE has editor hooks (`ManagedHooks/EditorDirector_Hooks.cs`, `EventAPI/MapEditor/*`) and XAML patching for a button. Persisting the choice per map: Map Archive mods can store custom data in the `.map`'s appended ZIP (`docs/guides/mod-types.md:230-265`); exact Lua/C# storage API not checked [unverified].

## 5. What a stock-only remap can and cannot achieve

Can (stock sprites, no Firefly art redistributed, just different selection):
- Swap desert sand for stock dry-grass / green-grass / rocky-earth frames of `tile_land_macros`.
- Swap palms (Oak/Birch/Pine GMs) to the olive-like `Tree_Chestnut` frames. Oak/Birch/Pine/Chestnut all have 148 frames (same growth/sway/fell layout presumably) so a whole-group remap is frame-compatible [frame counts verified, animation semantics unverified]. Apple (101), shrubs (25), cacti (17) differ.
- Hide cacti by mapping to a shrub frame; retint foliage (H4).

Blockers / risks:
1. **No European/green tree art exists in the DE atlas.** Despite SH1 GM names, all tree groups are desert art (`trees_sheet.png`). Cypress/oak/pine/olive looks need ORIGINAL art.
2. **Ground frames are not 1:1 interchangeable across families.** Each frame has baked height bumps and macro-pattern edges (`tile_land8` heights 34-40 px). A sand->grass remap needs a curated frame map by shape; random mapping gives visible seams [unverified until tried]. Transition frames (sand-to-oasis edges) exist only for the stock pairs.
3. Water/moat, cliffs, rocks and buildings keep their desert palette unless also remapped/retextured (see crusader-de-moats RESEARCH for water frame ids).
4. **Minimap is drawn by native code** into `radarMap` (`DLL_RunTick(... radarMap ...)`, `GameMap.ApplyRadarMap`), so the minimap keeps desert colours; no SE radar API (fog-of-war RESEARCH section 3).
5. Atlas overrides (H6) are boot-time and global; a runtime switch needs our own plugin code.
6. Animals (`body_camel`, `body_lion`, `body_hyena`, `body_crocodile`...) are also desert; `body_deer`, `body_rabbit`, `body_wolf`, `body_goat`, `body_cow` exist in stock [sprite groups verified in `spriteLoader.cs:308-384`].
7. Firefly art: a stock remap ships no Firefly pixels (only frame ids), OK. Any recoloured/derived frames (like the moats packages) are derived art and fall under the permission refusal.

## 6. Seasons / SH1 green tile sets

- No season/climate system found: no `season`/`winter`/`climate` identifiers in ACS render code; `SNOW` in `Enums.cs:331` is a colour-name enum entry.
  - **Corrected 2026-10-03:** the earlier conclusion that `resources.assets` contains no SH1 terrain was too broad. The final two `tile_land_macros` blocks visually match SH1 DE dry grass and rough earth, with matching frame geometry. See [retained terrain research](retained_high_terrain.md). This does not establish retained SH1 tree sets. One stray reference `GetSprite("XXXSH1 Big Tile")` (`SpriteMapping.cs:18`) has no matching sprite group in `resources.assets` [sharedassets1.assets not scanned].
- The DE ships only Crusader maps; Stronghold 1 DE is a separate game/install (not present here) [unverified whether its art could be referenced; licensing would be the same Firefly issue anyway].
