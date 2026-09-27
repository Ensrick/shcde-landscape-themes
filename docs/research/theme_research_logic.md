# SHCDE landscape theme: logic / editor / persistence feasibility

Sources: SE source `C:\Users\danjo\source\repos\shcde-script-extender` at commit `dc86a6b` = release **2.10.4** (same version as the `_shcdese_v2.10.4` snapshot, which is binaries only). Game types decompiled with `ilspycmd` from `...\Stronghold Crusader Definitive Edition_Data\Managed\Assembly-CSharp.dll` into `scratchpad\acs\*.cs` (SpriteMapping, spriteLoader, GameMap, gameTile, TilemapManager, EditorDirector, MapFileManager, FileHeader, Chimp). Paths below: `SE/` = `shcde-script-extender/src/SHCDESE.BepInEx/`, `BYZ/` = `shcde-byzantine-mod/runtime/preview/src/`.

## Bottom line

- **Creatures: reuse the stock chimp type, swap its sprites per theme.** Adding a new creature type is not realistic (fixed native tables).
- **Editor button: build Noesis controls in code and add them to `HUD_Main.LayoutRoot`** (the byzantine "- Preview" pattern). No XAML patch needed.
- **Persistence: solved by SE.** `ModSaveDataAPI` stores mod bytes in a zip that SE appends to `.map` and `.sav` files, for editor saves and game saves. The byzantine mod already uses it.
- **Rendering: every terrain tile, tree, shrub and animal sprite goes through `spriteLoader.GetGMSprite(GM, frame)`,** which reads the private `gmSprites[GM][]` arrays. A runtime theme switch can repoint whole GM groups (for example `GM_BODY_CAMEL`, `GM_TREE_*`, `GM_LAND`) at themed sprites, then redraw. Map logic is untouched.

## 1. Animals / creatures

`eChimps : UInt16` (`SE/Interop/Enums.cs:72`). There are no explicit values, so the ordinal gives the value. Animal entries:
DEER=44, LION=45, RABBIT=46, CAMEL=47, CROW=48, SEAGULL=49, COW=51 (farm), DOG=52, CHICKEN=62, WAR_DOG=67, BURNING_ANIMAL_BIG=68, BURNING_ANIMAL_SMALL=69, GOAT=86, HYENA=87, CROCODILE=88, CHIMP_NUM_TYPES=89. Also QUARRY_OX=9 and TRADER_HORSE=43.

Sprite files (`GM` enum, `SE/Interop/Enums.cs:1108`): BODY_DEER 91, LION 92, RABBIT 93, CAMEL 94, DOG 95, COW 63, CHICKEN 126, CHICKEN_BROWN 154, SEAGULL 167, CROW 168, ANIMAL_BURNING_BIG/SMALL 185/186, WOLF 203, GOAT 221, HYENA 222, CONDOR 223, CROCODILE 224. Atlas names: `body_camel`, `body_lion`, and so on (`SE/API/GameAtlasManagerAPI.cs:424+`).

Editor animal brushes (`eMappers`): MAPPER_DEER, LION, RABBIT, BEAR, CROW, SEAGULL, GOAT, HYENA, CONDOR, CROCODILE. There is **no MAPPER_CAMEL**, and BEAR, CONDOR and WOLF have no matching eChimps entry. So the brush names are partly legacy aliases from the original Stronghold, and which brush spawns which chimp is **[unverified]**. `MapEditorR3EventHooks.OnAnimalPlace` (`AnimalPlaceEventArgs.MappersValue`) can log the mapping in game.

**Why a new creature type is not realistic:**
- `CHIMP_NUM_TYPES` sizes native per-type tables. Example: `GamePathingManagerAPI.PATHFINDING_UNIT_TYPE_COUNT = (Int32)eChimps.CHIMP_NUM_TYPES` (`SE/API/GamePathingManagerAPI.cs:25`).
- `spriteLoader.gmSprites` is a fixed `Sprite[234][]` (`acs/spriteLoader.cs:10`).
- `SpriteMapping.getBodyImage` is a hard-coded switch on the GM file (`acs/SpriteMapping.cs:309`).
- The byzantine mod reached the same conclusion for units: every new unit rides a native "carrier" (`shcde-byzantine-mod/runtime/GARRISON_INTEGRATION.md:17,41`).

**Realistic approach: same chimp, themed sprite.** Two proven techniques:
- (a) **Hook `SpriteMapping.SetBodySprite(renderer, file, image, colour, altFrame, chopFeet, transparency)`** with MonoMod, and replace `renderer.sprite` when `file == 94` (camel) and the theme is Mediterranean. This is the byzantine pattern (`BYZ/SpriteSwap.cs:75-80`). SE hooks the same method itself (`SE/ManagedHooks/SpriteMapping_Hooks.cs:16`).
- (b) **Swap the `gmSprites[94]` / `gmAltSprites[94]` arrays** (private fields, reflection) when the theme is applied. Every draw path then picks up the change, including the editor placement ghost (`GameMap.cs:1231`).
- Either way, **the themed art must keep the stock frame layout** (frame count, facings, animation order) of the creature it replaces.
- `GameAtlasManagerAPI.RegisterAtlasOverride` is **global and only applied at sprite load**: "Must be called before sprite loading completes" (`SE/API/GameAtlasManagerAPI.cs:34-37`). It suits a permanent reskin but **not a per-map theme**.
- The camel lancer and heavy camel have their own GM files (208, 213), so they are unaffected.

## 2. Map Editor UI

**Byzantine pattern** (`BYZ/EditorButtons.cs`):
- Each frame it reads the game's `MainViewModel` through the private static field `instance` (`:43`), then finds `HUD_Main.FindName("LayoutRoot")` (`:113`).
- It adds a code-built Noesis `Button` toggle plus a `Grid` panel, with Z-index 100 (`:112-150`).
- Visibility is gated on `vm.IsMapEditorMode && vm.Show_HUD_Main && vm.MEMode == 1 && IsTroopTab(SubMode, buildScreenID)` (`:83`).
- The buttons call `EditorDirector.instance.placeBuildingInteraction(eMappers)` (`:172`).
- **No XAML file patch is involved.** A "Theme: Desert / Mediterranean" toggle can reuse this pattern and gate on the landscape/vegetation sub-mode instead of the troop tabs. The sub-mode IDs for those tabs are **[unverified]** and need logging of `vm.SubMode` / `buildScreenID` in game.

**Alternatives:**
- SE indexes XAML "patches" and overrides per asset path (`SE/API/GameAssetManagerAPI.cs:176`, `GetPatchesForPath` `:378`).
- `GameXAMLManagerAPI` has `FindGlobalElement`, `FindElementByName` and `TryHookElementDataContext` (`SE/API/GameXAMLManagerAPI.cs:1027-1079`).
- SE's own ImGui menu is another option; it already has an "archive for this editor map" action (`SE/ImMenu/UserMenuRenderer.cs:180`).

**Editor hooks available:**
- Load: `MapLoaderR3EventHooks.OnLoadSave` fires with `LoadingEditorMap = true` when the editor opens a map (`DLL_LoadSaveGame(..., bLoadingEditorMap)`, `SE/Detours/BulkMapLoaderDetours.cs:170-192`).
- `OnPostLoad` brackets `EditorDirector.postLoading`, so Unity-side setup is done at the Post phase (`SE/EventAPI/MapLoader/MapPostLoadEventArgs.cs`).
- Save: there is no public R3 save event, but `ModSaveDataAPI`'s save callback **is** the save hook. It runs inside the file write, with `SaveContext.IsMapEditorSave` (`SE/Detours/BulkMapLoaderDetours.cs:69-107,133-157`).
- `EditorDirector.SaveSaveGameOrMap(path, mapName, lockMap, tempLockOnly, mapSave)` (`acs/EditorDirector.cs:885`) is also a managed hook target if needed.
- Editor brush events: `OnSetTileType`, `OnVegetationPlace`, `OnAnimalPlace`, `OnDelete` and the height brushes (`SE/EventAPI/MapEditorR3EventHooks.cs:19-73`).

## 3. Persistence

**Use `ModSaveDataAPI.Instance.RegisterModDataHandler(id, saveCb, loadCb, unloadCb)`** (`SE/API/ModSaveDataAPI.cs`).
- Data lands at `_SE_ModData_<id>.msgpack` inside SE's zip. On every save, SE appends that zip to the `.map` or `.sav` file (`c_game_save_game_file` context hook plus `c_game_save_file_write`, `SE/Detours/BulkMapLoaderDetours.cs:69-107`).
- The zip is re-read on `OnLoadMap` (play a map) and `OnLoadSave` (save game or editor map) (`SE/API/GameMapArchiveManagerAPI.cs:117-139,325-350`).
- A map played from a themed `.map` therefore loads the theme, and in-game `.sav` files re-embed it because every handler is asked again on each save.
- **Proven in the user's own code:** `BYZ/HoplitePlacement.cs:120` persists Hoplite identities this way.

Gotchas (from code):
- **The load callback is NOT called when the map has no data or no archive** (`ModSaveDataAPI.cs:233-253`). The unload callback must reset the theme to Desert (same as the Hoplite handler).
- `LoadContext.IsSaveFile` is **true for editor-map loads too**, because `OnLoadSave` sets `_currentFileIsSaveFile = true` regardless of `LoadingEditorMap` (`GameMapArchiveManagerAPI.cs:117-124`). Do not gate on it.
- Loads fire twice (Pre and Post; noted in the source comment). Loading must be idempotent.
- A new unsaved editor map has no archive until its first save. `SetCurrentFileContext` then gives it a path and `EnsureArchiveExists` creates the zip on demand (`GameMapArchiveManagerAPI.cs:77-100, EnsureArchiveExists`).

**Map header:** `FileHeader` (`acs/FileHeader.cs`) holds only named fields: mapType, keeps, maxPlayers, hostileAnimals, world_size, workshopMap, trail, and so on. No spare field is known, so **do not repurpose header bytes**.

A sidecar file keyed by map name is possible but loses the theme on rename, copy or Workshop upload. The embedded zip travels with the file.

**Not confirmed:**
- Whether the appended zip survives Workshop upload and multiplayer map transfer (`Platform_Multiplayer.MapSendQueueItem` sends the file) is **[unverified]**.
- Whether vanilla (non-SE) clients tolerate the trailing bytes is **[unverified]**. SE ships this feature by default, so it is likely fine.

**What each event tells you:**

| Event | Gives |
|---|---|
| `OnLoadMap` | `FileName`, `MapName`, `CampaignMapID`, `bMultiplayerSave`, `TrailType`, `TrailID` |
| `OnLoadSave` | `FileName`, `LoadingEditorMap` |
| `OnStartMap` | `bMultiplayerSave` and `CampaignMapId` only; no file name (`MapStartEventArgs`) |
| `OnPostLoad` | `LoadData`, `FromSaveGame`; **the right moment to apply visuals** |
| `OnUnloadMap` | reset point |

`GameMapArchiveManagerAPI.GetCurrentFilePath()` returns the current file at any time.

## 4. Terrain / landscape data APIs

**Tile ground type:** `GameTileManagerAPI.GetTileType/SetTileType(tileId)` (`SE/API/GameTileManagerAPI.cs:831,844`). `TileType` is a byte of flags (`SE/Interop/Enums/TileType.cs`): NoneOrDirt 0, Foliage 0x01, DirtAndStones 0x02, Elevation1 0x04, Elevation2 0x08, **OasisGrass 0x10**, BeachOrWaves 0x20, **CoarseSand 0x40**, **ThickFoliage 0x80**.

**Tile logic:** `GetTilePropertyFlag` gives Sea, IsTree, TreeProximity, HasStone, HasIron, River, Ford, IsSwamp (marsh), IsPitch, IsMoat, farm bits and so on (`SE/Interop/Enums/TileProperty.cs`). Other accessors: `GetTileHeight`, `GetTileVegetationId`, `GetTilesInRect/Range`, and the raw layers `GetGfxLayer` (per-tile graphic IDs), `GetMacroLayer`, `GetChangedLayer`, `GetHeightLayer` and others (`GameTileManagerAPI.cs:179-293`).

**Vegetation:** `GameVegetationManagerAPI` offers query, create, delete, `GetType/SetType`, growth, and `GetAllVegetation(results, state, vegType)` (`SE/API/GameVegetationManagerAPI.cs`). Events: `VegetationR3EventHooks.OnVegetationCreate/Growth/Delete/TreeFell`.

`VegetationType` values: 1-4 trees, 5-9 Shrub1A-E, 0x0A Shrub2A, 0x0F AppleTree, 0x10-0x13 Shrub3A-D. **The two sources disagree on names:**
- The SE C# enum uses names from the original Stronghold (Chestnut/Oak/Pine/Birch; `SE/Interop/Enums/VegetationType.cs`).
- SE's reverse-engineering header gives the Crusader names: 1 **OliveTree**, 2 **DatePalm**, 3 **CocoPalm**, 4 **CherryTree**, 5-9 DesertShrub1 variants, 0x0A Cactus1, 0x0F **BigBush**, 0x10/0x11/0x13 Cactus2/3/4, 0x12 DesertShrub2 (`shcde-script-extender/ReverseEngineering/structs/Custom.h:5968-5989`).
- The two disagree on 0x0F (AppleTree vs BigBush). **[unverified]**

**Vegetation sprite files:** GM_TREE_BIRCH 29, PINE 30, CHESTNUT 31, OAK 70, SHRUB1 71, SHRUB2 72, APPLE 97, CACTII 200 (atlas names `tree_birch`, `tree_pine`, `Tree_Chestnut`, `Tree_Oak`, `tree_shrub1/2`, `tree_apple`, `tree_cactii`). Trees are drawn through `SetBodySprite` like units (`acs/SpriteMapping.cs:494-502`), so the section 1 hook or array swap covers them. Which GM file holds which Crusader tree (palm, olive and so on) is **[unverified]**; dump the atlases to confirm.

**Map editor brushes** (`eMappers`, `SE/Interop/Enums.cs:180+`):
- Ground: AREA, SEA, LAND, FOREST, SCRUB, BEACH, SHALLOWS, ROCKY, STONES, BOULDERS, PEBBLES, RIVER, FORD, IRON, MARSH, DIRT, GRASS, BIGROCKS, PLAIN1, PLAIN2, DUNES(340), SCRUBGRASS, ESTUARY
- Objects: BIGROCK1-5, POND1-8, SHRUB1A-E / 2A-E / 3A-D, CHESTNUT/OAK/PINE/BIRCH (tree brushes), WATERPOT, STATUE1-5, SHRINE1-5, WELL, GARDEN1-12

**Terrain tile sprite files** (all resolved through `spriteLoader.GetGMSprite`, `acs/SpriteMapping.cs:206-252`): GM_LAND 2 (`tile_land8` / `tile_land3`), MISC_LAND 12, SPECIAL_LAND 11, MACRO_LAND 55, LAND_AND_STONES 60, ROCKS 56, TILE_FLATTIES 157, FARMLAND 14, NEW_SEA 166, CLIFFS 9, RIVERS 13, ROCK_CHIPS 158.

## Rendering mechanics for a runtime theme switch (key for the asset side)

**Terrain:**
- Native code sends only *changed* tiles each tick. `GameMap` then calls `SpriteMapping.setGenericBuildingTileGraphic`, which caches the sprite in `GameMapTile.tileImage` (`acs/GameMap.cs:920-981`, `acs/gameTile.cs:172`).
- A theme switch must therefore do one of two things:
  - (i) Swap the `gmSprites[GM]` entries **and** remap every cached `GameMapTile.tileImage` (old Sprite to new Sprite dictionary), then call `TilemapManager.instance.triggerTMFullRefresh()` (`acs/TilemapManager.cs:333`; SE calls it from visualizers such as `SE/ImMenu/Visualizers/DebugGridVisualizer.cs:219-225`).
  - (ii) Force native code to resend all tiles, for example through the `ChangedGrid` layer. **[unverified]**
- A tint-only fallback exists: SE hooks `gameTile.SetTileColor` (`SE/ManagedHooks/GameTile_Hooks.cs:15`).

**Bodies and trees:** `SetBodySprite` is called on animation frame changes. After a swap, re-call it for each entry in `GameMap.chimps`, as `BYZ/SpriteSwap.cs:98-100` does. Static trees may not redraw otherwise. **[unverified]**

**Cost:** the array swap has zero per-frame cost. A `GetGMSprite` or `SetBodySprite` hook runs on every sprite set, which is a hot path.
