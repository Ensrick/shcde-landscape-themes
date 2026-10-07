# Unified landscape placement palettes — 0.4.0

The author rejected 0.3.1's tree-only dropdown and whole-map ground button.
This capsule replaces both with one **Landscape: Desert / Byzantine** dropdown.
It chooses the appearance of future terrain, tree/object and building placements.
Changing selection never changes map defaults, placement records or their revision.
The menu is editor-only. Native icon/text adaptation is a later task, as requested.

## User requirements recovered, 2026-10-07

> WE DO need a dropdown to toggle between which kind of landscapes and objects
> are placed ... We DON'T want that toggle to change what has been placed,
> only what WILL BE PLACED

> It should allow mixing and matching of tilesets and objects.

> Later will need new GUI elements and text to force them to match whatever
> dropdown tileset option is chosen. The tileset option does not change things
> on the map.

Desert palms and Greek oak/pine/cypress/olive appearances remain available using
the same native placement buttons under different landscape selections. Native
semantic types, growth, harvesting, terrain fertility and building costs do not
change. Unsupported art has native fallback; selecting a landscape does not
invent alternate art for an object with no installed variant.

## Identity and rendering

* G: logical native cell coordinates; one persistent appearance regardless of
  subsequent native surface-state changes. Map rotation uses the game's own
  coordinate conversion. Ground/slope/cliff and reviewed banks resolve their
  owner's saved palette; neighbours may refresh but are never assigned a style.
* T: logical coordinates plus native vegetation type; editor births use the
  selected palette, spread inherits parent appearance, deletion clears identity.
  Approved 0.3.1 oak frames/fall interpolation are unchanged.
* B: logical building origin plus native structure type; rendering any footprint
  cell queries its native building ID to recover that origin. Existing hovels
  keep their styles, new editor builds use selection; gameplay builds use the
  local ground style. Demolition leaves underlying G records untouched.
* Existing `LandscapeThemes/1` map flag is only the **legacy default**, read and
  preserved for older maps. There is no editor control that changes it. Old date
  palms stay native unless explicitly placed as Greek oak. V1 placement payloads
  still load. Embedded ModSaveData persists G/T/B in maps and saved games.

No global sprite bank is overwritten. Private reversible maps are split into
ground and building families. Restoring construction-underlay uses the ground
family. Tree/object render caches use their own placement coordinates. Cached
tiles are refreshed locally on terrain changes, and fully after load/rotation;
selection alone requests neither operation.

## Native brush observation

The installed DLL is SHA-256 pinned before hooks install. The SE's native
pathfinding-neighbour helper is **call-only**, not already detoured. Its arguments
name a single accepted centre; the helper updates neighbours internally using a
different function. A guarded detour records only that centre while inside an
editor terrain action, then forwards the original once.

Property-zero surface writes skip that helper. A guarded context hook at their
accepted block, after all rejection checks, records RBP=tile ID / R12=logical Y.
It changes no registers or native values. Surface cleanup and mirror calls are
inside the same managed brush scope; same-type painting cannot be discovered
with a before/after semantic-value diff, so no such approximation is used.

`tools/test_native_palette_cells_r3.py` runs shipped cell-kernel bytes in Unicorn,
not in the game process. The footprint iterator and external helpers are outside
this fixture. Twenty-two checks cover six surface types, same-type writes,
occupied/edge rejection, resource painting and cleanup. This is evidence for the
observed cell paths, not proof of live hook installation or visual acceptance.
Unicorn is a test dependency, not distributed with the mod: see its upstream
repository <https://github.com/unicorn-engine/unicorn> for its licence.

## Reproduce and review

Build this capsule against the installed game DLLs. Run the included palette
tests (28), installed-metadata binding checks (16), and the native byte emulator
(22). `tools/install_unified_palettes_r3.py` exports a committed capsule, checks
the complete 0.3.1 baseline, builds from that export and replaces only the DLL
and info.json. It refuses a running game and retains a rollback copy and receipt.
All 2,812 installed art/data files remain byte-identical. No game launch occurs.

Author in-game QA: choose Byzantine, paint dirt/grass and place trees and a hovel;
switch Desert and confirm everything already placed stays unchanged. Place the
native equivalents beside them. Repaint a small existing grass area with the
same brush under the other palette; only that footprint should change style.
Check rotation, height/banks, delete/replant, editor save/reload and Skirmish.

The plugin is not claiming palette-aware third-party clipboard or mass-edit undo.
Those tools write native arrays outside editor placement calls and need their
own metadata integration. Native menu art/labels follow in a separate change.
These limitations must not be used to reintroduce a global landscape toggle.
