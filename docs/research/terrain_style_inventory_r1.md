# Native terrain inventory and bright Greek theme proposals - 2026-10-06

Read-only source review; no art/export/install change. Appearance suggestions
below are **PROPOSED**, not confirmed replacements. Author's current constraints:
"this game is supposed to be a bit lush and bright"; forests must use the
existing Thin/Thick/Oasis replacements where trees can grow/spread; no separate
woodland-floor layer; coastal ground already fine. Preserve approved basic
ground R3 at29c682c. Earlier dry-theme wording does not override this direction.

## Counting method and evidence

There are **nine active base ground-art families**: eight complete152-frame
blocks plus the animated128-frame pitch block, together1344 referenced frames.
These are not nine enum values: Marsh/Pitch are property-selected families.
Elevation, deposits, impassable rocks and water use additional mechanisms.
Do not count each height brush, animation frame, pond or rock facing as a new
base terrain type. Macro1345-1648 blocks remain legacy/unproven native routing.

Primary local sources reread this turn:

- **A**: installed game `Assets/Text/crusader.txt`, bubble-help section labels
  Thick Scrub156, Oasis162, Scrub163, Earth and Stones165, Earth168, Driven169,
  Sea181, Shallow182, Beach183, Marsh184, Oil185, River186, Ford187, Foam188,
  Ripple189, big-rock facings190-194, Estuary196. Text names alone do not prove
  that a feature remains exposed as a distinct editor button.
- **B**: sibling `shcde-script-extender/deps/Override/Assets/GUI/XAMLResources/HUD_Main.xaml`:
  height controls3765-3918; land4163-4298; water4324-4517; big rocks4764-4840.
  Shallow/Foam/Estuary labels exist in A, but current B has pond structure
  commands in those regions, not matching MAPPER_SHALLOW/FOAM/ESTUARY buttons.
  Actual live display of those older tools and precise frames remain unverified.
- **C**: sibling `shcde-script-extender/src/SHCDESE.BepInEx/Interop/Enums/TileType.cs`:
  eight flag bits plus NoneOrDirt. Elevation1/2 are included, not extra soil
  materials. Beach and Waves share a bit.
- **D**: same folder `TileProperty.cs`: Sea, River, Ford, IsSwamp, IsPitch,
  HasStone, HasIron, ImpassableEdge; composite Swamp/PitchResource.
- **E**: `tile_inventory.md`, local native-code/pixel research, corrected2026-10-03;
  base frame selection from FUN_1800650c0/065830. Its farm-threshold/tree-speed
  and some resource/water sprite mappings remain unverified. Do not turn its
  old broad frame-count estimates or visual guesses into new proof.
- **F**: `rock_terrain.md`, fresh pixel corrections and resource mapping limits.
- **G**: ignored `work/legacy_terrain/crusader/inventory.json`, extracted counts:
  land_macros1648, land8/chevrons512 each, rocks740, land3195, cliffs65,
  land_and_stones512. Read from local game assets; no redistribution of pixels.

## Nine base ground families

| Native type | Actual source family | Suggested appearance | Evidence |
|---|---|---|---|
| Earth | GM55,305-456 | Keep approved shared dirt and2% grass; bright warm neutral soil, crisp grain, not orange desert sand | A168; B4240; C NoneOrDirt; E |
| Earth and Stones | GM55,153-304 | Approved rocky-soil candidate with pale textured small stones and5% grass; connect colours to shared dirt | A165; B4163; C DirtAndStones; E |
| Scrub (Thin) | GM55,761-912 | Keep approved warm-green30% grass with smaller irregular patches | A163; B4259; C Foliage; E |
| Thick Scrub | GM55,1193-1344 | Keep approved60% green grass and sharp finish; use it unchanged beneath spreading forest | A156; B4298; C ThickFoliage; E |
| Oasis Grass | GM55,457-608 | Keep approved90% lush warm-green cover, richest meadow/forest ground; preserve fertility logic | A162; B4278; C OasisGrass; E |
| Driven Sand | GM55,609-760 | Proposed fine pale limestone gravel/scree over shared earth, occasional plants; visually distinct from larger stone scatter and no artificial raised lumps | A169; B4183; C CoarseSand; E |
| Beach | GM55,913-1064 | Keep existing coastal ground, as requested | A183; B4344; C BeachOrWaves; E |
| Marsh | GM55,1-152 | Bright green reeds/rushes with darker wet soil, small water glints; vibrant wetland, clear soggy/unbuildable character | A184; B4441; D IsSwamp; E |
| Oil/pitch ground | GM55,1065-1192 | Dark glossy pitch pockets amidst greener marsh edges; retain distinct black resource patches and animation | A185; B4460; D IsPitch/PitchResource; E |

Rocky R2 field was not itself a verified runtime assignment to Earth-and-Stones
versus Driven Sand. The table proposes using it for Earth-and-Stones and a
distinct finer gravel treatment for Driven Sand; native routing/export remains
to be decided and tested. Previous installed Driven Sand replacement is separate.

## Additional terrain features and water

| Native element | Suggested appearance / action | Evidence |
|---|---|---|
| Rocks (impassable) | Pale warm-grey fractured limestone with solid shadows, vegetation in a few crevices; clearly solid terrain | A164; B4202; D ImpassableEdge; E/G tile_rocks8 |
| Big Rocks (N/E/S/W/random-facing) | Related limestone boulders/crags; five placement controls, not five soil types | A190-194; B4764-4840; F tile_land3 1-32 |
| Boulders / quarry deposits | Keep current identifiable stone-resource deposits for now; any later recolour should relate to limestone and preserve depletion states | A166; B4221; D HasStone; E/F exact state mapping unverified |
| Iron deposits | Keep visible rusty red-brown mineral streaks in grey rock; dark metallic flecks, avoid confusing with quarry stone | A167; B3842; D HasIron; E/F exact sprite mapping unverified |
| Hill and Mountain brushes / slope tops | Same underlying palette as flat soil; sharp surface grain, scattered stone and grass where supported; no desert-only slope colour | A158-159; B3765 onward; C elevation; E/G tile_land8 |
| Mid Plain / Hi Plain | Raised ground with compatible top surface; elevation alone must not change ground colour or fertility | A160-161; B MAPPER_PLAIN1/PLAIN2; C Elevation1/2; E |
| Raised side faces / cliffs | Warm grey/off-white limestone, darker cracks and bright exposed faces; match rocks and slope tops | E/G tile_chevrons/tile_cliffs; retain water-like cliff frames separately |
| Sea | Keep coastal appearance; existing bright blue water is a suitable starting point | A181; B4324; D Sea; E water |
| River | Clear blue-green flow with richer green banks; preserve existing flow and impassability | A186; B4384; D River; E water |
| Ford | Shallow water over visible pale stones, readable crossing; preserve passage rules | A187; B4403; D Ford; exact frame mapping unverified |
| Shallow (text-named) | Keep coastal treatment; pale turquoise/translucent-looking shallows if separately exposed | A182; B exposure unverified; E frame mapping unverified |
| Estuary (text-named) | Preserve coast; blend river blue-green to sea without stark muddy strips if a distinct feature exists | A196; B exposure unverified; E frame mapping unverified |
| Foam (text-named) | Keep white surf detail and animation | A188; B exposure unverified; E frame mapping unverified |
| Ripple Feature | Keep subtle bright ripples; avoid heavy visual noise | A189; B4517; E exact frames unverified |
| Pond objects | Keep current ponds initially; optional greener reed margins consistent with Marsh | B STRUCT_POND_LARGE/SMALL/5/7; structures, not base soil types |

Separate optional art: `tile_farmland` is worked farm soil/crops, `tile_flatties`
building floors, `rock_chips` debris, `pitch_ditches` engineer traps. They are
not extra editor base terrain. `tile_land_and_stones` has512 frames but native
usage remains unresolved; do not assign a new terrain type from its filename.

## Next review scope

Proposals only: prioritize slopes/raised sides, impassable rocks and bright marsh
vegetation. Retain current coast and approved grass/soil while reviewing these.
No extra woodland-floor tile family or new fertility/tree-growth rules.
