# SHCDE desert terrain inventory (for a 1:1 "eastern Byzantine" tileset)

Read-only research, 2026-09-27. Nothing launched or installed; the Ghidra runs were `-readOnly`.

**2026-10-03 correction:** the final two macro blocks visually match terrain in
the installed Stronghold 1 DE. The old blanket "No SH1 tiles" conclusion was
incorrect. See [retained high-terrain comparison](retained_high_terrain.md) for
the pixel comparison, dimensions, native-layout checks and preview-only mappings.

Tags: **[code]** = read in decompiled native `CrusaderDE.dll` (Ghidra project `C:\Tools\ghidra_projects\shcde`) or managed ACS. **[text]** = the game's own text (`Assets\Text\crusader.txt`, `StreamingAssets\Help\*.html`). **[SE]** = SHCDE-SE source. **[px]** = I looked at the pixels. **[unverified]** = not found in source.

## Evidence files (all in `scratchpad\`)

- `tiles\m_<a>_<b>.png`: contact sheets of `tile_land_macros`, one per 152-frame block. The yellow number above each tile is its sprite id.
- `tiles\land8_all.png`, `las_all.png` (land_and_stones), `rocks_a/b.png`, `land3_all.png`, `small_combo.png` (farmland, flatties, cliffs, rock_chips, pitch_ditches).
- `tiles\crops\<group>\*.png`: per-frame crops of groups the moats repo had not extracted (`tiles\extract.py`, UnityPy). All other crops are in `crusader-de-moats\_extracted\crops\`.
- `logic2_refs.txt`, `logic2_funcs.c`, `terrain_gfx.c`, `gfx_scalars.txt`: Ghidra output. `GfxScalars.java` is the scan script.

## 0. How ground art is chosen (the key to a 1:1 swap)

1. **The map stores a semantic ground type per tile.** This is the `Logic2` byte layer, flags `TileType` (`SE Interop/Enums/TileType.cs`, native offset `0x9D2500`). Resources and water are separate property bits (`TilePropertyFlag`: Sea, River, Ford, IsSwamp, IsPitch, HasStone, HasIron...).
2. **The native engine turns that type into a packed gfx value `GM<<16 | image`** (`gfx_layer` +0x140900) [code]. The derivation lives in `FUN_1800650c0` (flat ground) and `FUN_180065830` (everything else).
3. **Unity draws `spriteLoader.GetGMSprite(GM, image)`** [code, ACS `SpriteMapping.cs:206-226`].
4. **Sprite id = the number in the sprite name.** `addGMFile` puts `"tile_land_macros 457"` at index 457 (`spriteLoader.cs:533-599`).

So a replacement is a per-(GM, frame) repaint. It keeps gameplay only if every frame keeps its footprint and its meaning.

### TileType -> tile_land_macros (GM 55) block map [code: FUN_1800650c0]

Each ground type owns one **152-frame block**. The code bases are 0-based (`0x370000`, `0x370098`, ...). The pixels show each block's art in sprite ids **base+1 .. base+152** [px].

| Priority | Condition | Code base | Sprite ids | In-game brush name [text] |
|---|---|---|---|---|
| 1 | `IsSwamp` property | 0 | 1-152 | Marsh |
| 2 | TileType & 0x02 DirtAndStones | 152 | 153-304 | Earth and Stones (`MAPPER_DIRT`) |
| 3 | & 0x10 OasisGrass | 456 | 457-608 | Oasis Grass (`MAPPER_GRASS`) |
| 4 | & 0x40 CoarseSand | 608 | 609-760 | Driven Sand (`MAPPER_DUNES`) |
| 5 | & 0x01 Foliage | 760 | 761-912 | Scrub (`MAPPER_SCRUB`) |
| 6 | & 0x80 ThickFoliage | 1192 | 1193-1344 | Thick Scrub (`MAPPER_SCRUBGRASS`) |
| 7-8 | & 0x04 / 0x08 Elevation1/2 | 304 (other sub-offset) | 305-456 | (height brushes) |
| 9 | & 0x20 BeachOrWaves | 912 | 913-1064 | Beach |
| 10 | none (IsLand) | 304 | 305-456 | Earth (`MAPPER_LAND`) |
| - | `IsPitch` property | 1064 + variant*16 | 1065-1192 (8 x 16) | Oil [code FUN_180065830 `0x370428`] |
| - | **none found** | - | 1345-1496, 1497-1648 | not referenced by either derivation function [unverified: possibly unused or legacy] |

**How the brush names map to TileType bits.** The names come from the bubble-help strings. `HUD_Main.xaml` binds each `MAPPER_*` to `TEXT_BUBBLE_HELP_TEXT_n`, and crusader.txt section `>>9` line (116+n) holds the string: 162 = "Oasis Grass", 163 = "Scrub", 156 = "Thick Scrub", 165 = "Earth and Stones", 168 = "Earth", 169 = "Driven Sand", 160/161 = "Mid Plain"/"Hi Plain". The brush->bit link itself is inferred from the name plus the pixels. The native brush handler was not traced [partly unverified].

**Layout inside each block** (offsets are 0-based from the code base) [code]:

| Offsets | Frames | Use |
|---|---|---|
| +0..19 | 5 x 4 | singles by shade |
| +20..27, +28..35 | 2 x 8 | variant sets |
| +36..51 | 16 | 2x2 macro, 4 pieces x 4 patterns |
| +52..87 | 36 | 3x3 macro, 9 x 4 |
| +88..151 | 64 | 4x4 macro, 16 x 4 |

The macro selection tables are at `DAT_1802d4900/4a00/4b00`. Visually, the first ~36 frames of every block are raised, shaded mounds; the rest are flat or sloped diamonds [px]. **Every block has the same shape, so an analogue block must copy this layout frame for frame.**

**No cross-type transition frames exist for land.** I inspected every land block, `tile_land8`, `tile_land_and_stones` and `tile_rocks8`. None has half-and-half tiles (for example sand->grass). Type borders are hard per-tile edges, softened only by grass tufts overhanging the diamond [px]. Frames with notched outlines are slope shapes, not type edges. Dedicated transition art exists only for **water** (`tile_sea_shore` 816, the bank sets in `tile_sea8`) [moats RESEARCH 1.5].

## 1. Terrain kinds

### Oasis Grass (TileType 0x10): the only farm-fertile ground
- **Farms.** All four farms (wheat, hops, apple, dairy) "must be placed on fertile oasis grassland" [text: `Help\st30/31/32/33_*.html`].
  - Placement errors (crusader.txt `>>78`): "Farms must be placed on an oasis.", "This land is not fertile enough." and "Farms must be placed on the valley floor." The last one implies a height rule too.
  - SHC DE has no olive farm. "Olive Tree" (line 286) is only the editor tree `MAPPER_CHESTNUT` [text].
  - The native fertility test was not located. No `TEST Logic2,0x10` in a placement routine, and the Logic2 pointer is never read [code: logic2_refs.txt]. The partial-coverage threshold and whether Thick Scrub also counts are **[unverified]**.
- **Ground under buildings.** When a building is placed, footprint tiles whose TileType & 0x90 (Oasis|Thick) is set are repainted 0x80 (Thick Scrub); otherwise they become 0x02 (Earth and Stones) [code FUN_180074da0, FUN_180076060 -> FUN_18006fe90].
- **AI / granary.** Campaign text says a granary or keep near the oasis speeds apple and hops output (crusader.txt 2638, 2694). This is farm-distance flavour, not a terrain mechanic [text].
- **Trees and walking.** Tree growth and walk speed are [unverified].
- **Look [px], 457-608.** Medium olive-to-yellow-green grass, dense blades, a few pale stones. 473-492 are darker blue-green mounds.
- **Frames.** 152. No edge set.

### Scrub (0x01)
- **Rules.** Not fertile per the help text; buildable [unverified details].
- **Look [px], 761-912.** Pale tan cracked earth with sparse green grass tufts, dry twigs and a few limestone rocks. 777-796 are darker, grassier mounds.

### Thick Scrub (0x80)
- **Rules.** Painted under buildings placed on grass. Also auto-set on empty tiles next to a River tile whose Logic2 has 0x10 or 0x40 [code FUN_180072950]. Fertility [unverified].
- **Look [px], 1193-1344.** Patchy green grass clumps over tan pebbly soil; greener than Scrub, sparser than Oasis. 1209-1228 are dark mounds.

### Earth (no bits) and Elevation 1/2
- **Look [px], 305-456.** Pale khaki cracked hardpan (dried-mud crack network), fairly flat colour. 321-340 are darker brown mounds.
- **Rules.** Default buildable land.

### Earth and Stones (0x02)
- **Look [px], 153-304.** Warm tan cracked earth with scattered pale limestone chunks, the odd green tuft. 177-188 are dark brown cracked-mud mounds, also used for hills [code `0x3700b4`].
- **Rules.** The default ground left under non-grass buildings [code].

### Driven Sand (0x40)
- **Look [px], 609-760.** Orange-tan granular sand with salt-and-pepper grain and darker speckled patches. It reads as coarse sand/gravel, not smooth dunes.

### Beach (0x20)
- **Look [px], 913-1064.** Flat fine yellow sand with small white/grey pebbles and shells; 929-948 are darker brown mounds.
- **Rules.** The same bit marks sea waves [SE TileType.cs]. Beach-to-sea uses GM_LAND 0x0002xxxx [SE native-grids.md].

### Marsh (IsSwamp property)
- **Rules.** Passable, unbuildable [SE TileProperty.cs]. "Making any troop movement slow going" [text 3609, flavour; speed number unverified].
- **Look [px], 1-152.** Dark grey-green wet ground with green and yellow reed tufts. 33-44 are raised mounds of dense green (33-36) and yellow-green (37-44) grass.
- **Other art.** Some wet-edge art may come from `tile_sea8` 205-332 (FUN_180065830 writes GM5 204/268/300/332 bases) [code; which of marsh or river uses it is unverified].

### Oil / pitch (IsPitch = swamp + pitch)
- **Rules.** Unbuildable except the pitch rig: "Pitch rig must be built on oil in the marsh." [text; SE].
- **Look [px], 1065-1192.** Dark grey oily ground with black tar bubbles. 8 variants x 16 animation frames.
- **Pitch ditch.** The engineer-dug `pitch_ditches` (GM 140) is 8 frames of black glossy ground [px].

### Rocks (MAPPER_ROCKY): impassable
- **Rules.** Tile flag `ImpassableEdge 0x80` -> GM_ROCKS frame `(rand&7) + shade*8` [code `0x380000`]. Impassable [SE].
- **Look [px], `tile_rocks8` 740.** Brown/ochre sandstone outcrops: many multi-tile tall rock-face pieces up to about 300 px, plus flat rocky ground diamonds.

### Boulders = stone deposit (HasStone)
- **Rules.** The quarry is placed "where you see a group of sandstone boulders" [text st20]. Passable and buildable [SE].
- **Look [px], `tile_land3`, corrected 2026-10-03.** Frames 33–96 include cream/dark stone piles and larger boulders. The earlier classification of 97–112 and 239–256 as boulder piles was wrong: sampled 97/105 show paving, 239/247 show ore-like clumps. Exact gameplay/depletion mapping remains unverified; see [rock research](rock_terrain.md).
- **Frame mapping.** `FUN_180065830` uses GM12 bases `0xc0020/30/40/50` and `0xc00ee`. Exact id -> state [unverified].

### Iron (HasIron)
- **Rules.** The iron mine sits on "rust colored rock on the tops of hills" [text st05]; "Iron mine must be built on Iron ore." [text].
- **Look [px], corrected 2026-10-03.** Sampled `tile_land3` 239/247 show rust-brown ore-like clumps. The earlier 291–306 iron range was incorrect: sampled 291/299 show stakes/logs. Confirm exact native IDs before modifying resource sprites.

### Big rocks / crags (MAPPER_BIGROCK1-5)
- **Look [px], corrected 2026-10-03.** `tile_land3` 1–32: dark grey-olive jagged crags already present in Crusader; 33 onward starts small stone piles.

### Hills and slopes (GM_LAND, `tile_land8` 512)
- **Rules.** Used by height: `(rand&3) + shade*4 + ((h>>3)*32 - 32)` [code FUN_180065830 `0x20000`], i.e. 16 height bands x 32.
- **Look [px].** Coarse tan sand heaps, lighter to darker by shade.

### tile_land_and_stones (GM 60, 512)
- **Look [px].** Dark grey boulders in olive-brown dry grass.
- **Use.** Only one native reference was found (`0x3c886c` in FUN_1800de7a0). **Where it is drawn is [unverified]**; it may be a big-rock base.

### Cliffs and pillars
- **`tile_cliffs` (GM 9, 65), corrected 2026-10-03.** Early frames are tall sandstone rock faces in Crusader and grey fractured faces in SH1 DE. Later sampled frames are grey-white waterfall-like strips, not ordinary rock. Frame 65 differs in dimensions/anchor between games; do not bulk-remap the family. See [rock research](rock_terrain.md).
- **`tile_chevrons` (GM_PILLARS, 512).** The side faces of raised terrain; not inspected.

### Water [moats RESEARCH 1.5]
- **Sea** = GM166 `tile_sea_new_01` (937) + `tile_sea_shore` (816 shore transitions). Impassable, unbuildable.
- **River** = GM5 `tile_sea8` green set (205-340 banks, 1805-1864 flowing). Impassable.
- **Ford.** Passable, unbuildable [SE]; its frames are [unverified].
- **Shallow, Estuary, Foam, Ripple** brushes [text 298, 312]: their frames are [unverified]. The rest of `tile_sea8` (1159) is foam and wave animation.

### Not ground (only if the theme wants them)
- `tile_farmland` 62: tilled soil 1-16, wheat stages 17-32, hops poles 33-53, fence posts/scarecrows [px].
- `tile_flatties` 46: building floors (stone slab, paving, planks, dug earth).
- `rock_chips` 32: debris particles.

## 2. Inventory limits and retained blocks [px + code]

- No green European ground: the "grass" is desert oasis grass.
- Retained SH1-style dry grass and rough earth are present in the last two macro
  blocks; comparison against the installed SH1 DE confirmed matching art/layout
  on 2026-10-03 (small pixel differences; not identical files).
- No land transition sets.
- Two unreferenced 152-frame macro blocks, 1345-1648:
  - 1345-1496: yellow straw/dry tall grass on dark soil.
  - 1497-1648: one rough-earth family. Its single/slope pieces have tall dry tufts;
    later macro pieces show dark rocky ground. Do not treat these as separate
    reed and earth terrain types.

## 3. Frame count for a full replacement

| Family | Frames | Needed for 1:1? |
|---|---|---|
| tile_land_macros (8 referenced blocks + pitch) | 1344 | yes |
| tile_land_macros unreferenced 1345-1648 | 304 | only if proven used |
| tile_land8 (hills/slopes) | 512 | yes |
| tile_rocks8 | 740 | yes |
| tile_land3 (terrain part: crags, boulders, iron) | ~150 of 195 | yes |
| tile_land_and_stones | 512 | probably |
| tile_cliffs + tile_chevrons | 65 + 512 | yes (terrain sides) |
| pitch_ditches | 8 | yes |
| **Land subtotal** | **~3,840 (4,150 with the 304)** | |
| Water: tile_sea8 + sea_new_01 + sea_shore | 1159 + 937 + 816 = 2,912 | if water is re-themed |
| Flora: 4 trees x 148 + apple 101 + shrubs 2x25 + cacti 17 | 760 (+ alt "x" frames, count unverified) | yes |
| Farmland / flatties / rock_chips | 140 | optional |
| **Everything** | **~7,650-7,960** | |

Minimum for "desert ground only" (the 8 macro types + pitch + hills + rocks + deposits): about **2,750 frames**.
