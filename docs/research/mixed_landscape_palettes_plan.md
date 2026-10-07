# Queued mixed-landscape editor palettes and Kermes oak — 2026-10-07

**Historical planning snapshot.** Current implementation and scope correction:
[unified placement palettes](../../runtime/releases/mixed_palettes_r3/README.md).
Installation authority is the versioned receipt, not this original queue status.
Preserve current terrain candidates, native palms, pines/cypresses, both olive
looks and all existing building variants. This is separate from ground-only
R8 review; no source art or runtime is changed by this plan.

## Author's intended behaviour

The final direction is an editor landscape palette menu, initially Desert and
Byzantine/Mediterranean, extensible to more palettes. Choosing a palette changes
what the editor's brushes/menu will place next. It does not repaint the whole
map or change previously placed terrain, trees, objects or buildings. Both
versions remain available: date palm plus Kermes oak, native olive plus Byzantine
olive, etc. Map makers can combine a Greek coastline and desert on one map.
The mixed appearance must persist in editor maps, saved games and gameplay.
The initial binary “non-native” toggle is an optional shortcut, not the data
model: it cannot scale cleanly to three or more palettes.

## Current implementation limitation, read-only source inspection

- `runtime/src/ThemeState.cs` holds one map-wide Desert/themed flag and writes
  `LandscapeThemes/1 <name>` through ModSaveDataAPI.
- `TreeSwap.cs` gates tree/org/fly/body routing and refresh on `state.Themed`.
  This renders one look for a handled tree category across the current map.
- `ThemeApplier.cs`/`TileSwap.cs` use the active global sprite replacement table;
  they cannot alone identify a different landscape on each painted tile.
- `TreeArt.cs` already loads private sprite families rather than globally
  overwriting native gmSprites. Keep that separation for palette-specific art.

Therefore, only swapping menu icons or temporarily toggling ThemeState would
be incorrect: later refresh/load could change previously placed versions. Do
not implement the selector by calling `ThemeState.Set` or globally replacing
game sprites. Source inspection is not proof of new native hook feasibility.

## Required implementation, in small reviewable steps

1. **Stable appearance catalogue.** Define palette IDs (`desert`, `byzantine`,
   future names), appearance IDs and native semantic types separately. A tree's
   visual style does not change harvesting behaviour. A terrain style does not
   change fertility, farm placement, elevation or pathing. Preserve existing
   source/art versions; add new entries instead of overwriting a native slot.
2. **Persistent placement identity first.** Investigate native placement hooks,
   object allocation/removal, save/load IDs, terrain painting and undo/redo.
   Store palette/appearance/variant per placed object and palette per terrain
   cell, with stable map coordinates. Runtime render object IDs and Unity
   instance IDs are not assumed persistent; prove a binding survives reload and
   ID reuse before relying on it. Terrain cells need their own representation.
3. **Migration and defaults.** Old maps retain their current Desert or Byzantine
   map-wide appearance as a legacy default. Explicit new placements override it.
   Switching the editor palette does not change that default or any old object.
   Version new map/save metadata, keep reading the old header, and test map
   rotation, deletion/reuse, clipboard and undo/redo. Define visible fallback
   for missing palettes instead of corrupting saved identity.
4. **First mixed-tree proof.** In a separate prototype, place one native date
   palm beside one themed counterpart and preserve them through save/load,
   skirmish and growth/harvesting. Resolve body/shadow/wind/chopped frames from
   the same stored appearance. Regrowth/spread inherits the source appearance,
   never the currently selected editor menu. Confirm exact date-palm group,
   lifecycle/state mapping and wood yield from current game data first.
5. **Editor palette UI.** Add native-style palette selection controlling the
   placement list, ghost preview and brush appearance. Test that ghosts match
   committed objects and palette switching touches only UI/next-placement state.
   Present both native and themed species explicitly; do not hide native palms.
6. **Mixed terrain and buildings.** Extend lookup to per-cell terrain and
   per-building identity. Show an adjacent Greek/desert test patch first; handle
   cross-palette edges, height surfaces and slope/shadow routes as well as native
   terrain-type transitions. Keep beach/marsh/pitch/water portions and gameplay
   roles intact. Building roofs, walls, construction phases, damage/fire,
   footprint previews and shadows must follow the same placed appearance.
7. **Review/deployment.** Offline persistence/routing tests and matched previews
   first. Install from a versioned commit only when specifically requested and
   the game is closed. The author performs in-game tests; no desktop control or
   game launch is authorized by this plan.

The relevant hooks and persistence services must be researched and proven.
This document does not claim the current Script Extender already supplies all
of them. Shared resources and stable IDs should allow later mod interoperability.

## Kermes oak candidate and asset intake

[Kew identifies Quercus coccifera](https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A295963-1)
as a Mediterranean shrub/tree native to Greece and Crete. It fits the region.
Do not assume the downloaded generic oak already depicts that species: inspect
its leaf shape, canopy and scale before adapting or labelling the resulting art.

Downloaded `animated-oak-trees.zip` is [Animated Oak Trees by Jagobo](https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e).
The [primary model API](https://api.sketchfab.com/v3/models/fcb0374d91334eb7a119bfc316167f7e)
reports downloadable=true, author Jagobo and CC Attribution with the
[CC BY4.0 licence URL](https://creativecommons.org/licenses/by/4.0/), verified
2026-10-07. Attribution and a change notice are required; this is not CC0.
Credits are recorded in CREDITS.md before any import.

Portable intake receipt: `docs/assets/animated_oak_intake_2026-10-07.json`.
It records the100,278,262-byte archive SHA-256, all six model/texture file hashes,
source API/evidence hash, author and licence. No signed download URL is retained.
Inspection read the GLB JSON only: six meshes,3,080 nodes,three skins, one
`WindSwayAnimation` with9,213 channels. No model was imported, rendered or
installed; no downloaded geometry is committed by this planning task.

Before art work: copy/extract verified files into a dedicated source directory,
register every model/map hash in the landscape registry, and run provenance
preflight. Preserve source animation; inspect full-cycle sway and rendering cost.
The supplied wind clip does not prove growth or harvesting animations exist.
The native tree contract still needs all camera views, growth appearances,
wind/gust, cuts/partially harvested states, fallen/segment/depleted states and
shadows with correct pivots/coverage. Match the established tree frame schema
from current game data; do not replace a bush or silently discard palms.

First art deliverable is a Kermes-oak candidate preview using the established
tree lighting, compared at actual game size. Source/species suitability and
complete lifecycle are separate acceptance steps. L-18 is required for keeping
that oak and date palms independently placeable on the same map.
