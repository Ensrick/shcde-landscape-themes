# Mixed tree palettes R1, 2026-10-07

**PROPOSED.** Oak lifecycle and tree palette runtime are complete offline
candidates. Neither is installed or accepted in game. Full mixed terrain and
buildings from the broader plan remain open; this is the tree implementation.

## Delivered

`runtime/releases/mixed_palettes_r1/` freezes version0.3.0 on installed ground
R1 source960ec39d4f786b461158ab52f5683b4bc33b6f71 (version0.2.7). It does not
edit the held canonical runtime, frozen groundR1, installed game or GroundR8.

The editor selector is **Trees: Desert / Trees: Mediterranean**. Selecting a menu
changes future tree placement ghosts/appearance; it does not repaint existing
trees or set the old map-global terrain flag. Old map-wide terrain/building
rendering remains in place for compatibility, pending its separate migration.
New maps retain their old native terrain default; this tree menu is not yet a
Greek/desert terrain brush.

Each placed tree gets a palette keyed by logical tile x/y and semantic vegetation
type, never a pooled renderer/native object ID. Metadata is saved with the Script
Extender's ModSaveDataAPI under `LandscapeThemes.Palettes`; the previous legacy
map-default record remains readable. Render overrides are private to each tree,
not written into global sprite banks. Native body restoration bypasses our ghost
override so selecting Mediterranean cannot repaint an existing desert palm.

Successful native create events inside a managed editor-placement wrapper capture
the current selection, including mirrored placements in the wrapped call. Delete
events clear coordinate identities. Natural growth is wrapped around the actual
parent so children inherit that tree's palette independently of the selected UI.
The extender declares an R3 growth event but its current implementation does not
raise it; the managed growth handler wrapper addresses that gap. No hardcoded
native executable patch is installed. These wrappers compile but have not yet
been exercised in the game.

Old maps lacking explicit tree records use their legacy default, **except date
palms always default to native**: they were not replaced by the earlier Byzantine
forest. Explicit Mediterranean type2 is the new oak, not a bush replacement.
Future unknown palette identifiers retain their saved bytes with native rendering
as fallback. Corrupt metadata is rejected transactionally, retaining legacy look.

## Complete oak candidate

`art/kermes_oak/`:4 growth stages,4 facings,25 wind poses per stage, stage-specific
fall/canopy reduction/log/stump states, withered state; **592 frames**. All crops
preserve native pixels and rooted pivots. SceneSHA256:
`56544bb29059676fb256825c7ce348335281efc30304dfc0535c13867e27824f`.

Original creator Jagobo, Animated Oak Trees, CC BY4.0; licence evidence, all6
source hashes and archive digest are recorded. Generic donor leaf silhouettes
are retained: stylized Kermes oak, not exact species geometry. The pinned build,
material, contact/felling, render and package recipes are in tools/ and the art
README. No downloaded model is committed. The provisional atlas is review
evidence, not an approved FINAL export.

## Verification

- Build0.3.0 against installed game/Script Extender:0 errors,0 warnings.
-13 offline persistence checks: menu immutability, mixed save/load, type isolation,
 deletion/replant, parent inheritance, namespace isolation, future-ID fallback,
 transactional corrupt-input rejection, bounds, concurrent writes and reset.
- Actual installed nativeTree_Oak contract:148 frames, exact IDs0..147.
- Reopened scene checks25 poses: finite geometry, standing topology, ground
 clearance,82° settled falls and capped rooted stumps in all four growth stages.
-592 atlas frames: no clipping, rooted pivots in range, exact source crop pixels;
 four atlas hashes stored in candidate manifest/checks. Growth, wind/gust and
 felling/harvesting proof sheets inspected offline.

## Author QA after art approval and committed deployment

1. Open an existing Byzantine map: previous forest remains, previous date palms
 remain palms. Native map also retains native trees.
2. In trees menu choose Mediterranean and place date-palm type: ghost and placed
 image should be oak. Switch Desert: next one is palm; earlier oak remains oak.
3. Rotate all four cameras and inspect all four growth ages, shadows and roots.
4. Save, reload in editor, then play the saved map in Skirmish: appearances persist.
5. Delete oak, replant palm at same tile; test mirrors and native editor undo/redo.
 Undo/copy-paste appearance capture is not certified by offline tests.
6. Advance natural spread, checking each tree's child keeps its parent appearance
 even when the selected tree menu is the opposite one.
7. Cut each growth age: fall, canopy reduction, timber/logs and stump are continuous
 and retain orientation. Verify native ghost scale and actual wind/gust timing.

## Remaining broader plan, L-18

Per-cell ground and per-building identities are reserved as separate namespaces
but have **no placement/render integration yet**. Native terrain brush research
shows a table-driven footprint and native eligibility checks; treating brush size
as a square radius or inferring changed tile values would lose skipped cells and
same-type palette repainting. `tools/inspect_native_palette_brush.py` records a
read-only audit under work/. It is research, not a deployed hook. Implement exact
paint footprint observation, terrain edge routing, building lifecycle/footprint
rendering and undo/copy-paste synchronization before offering a landscape-wide
palette selector. Do not mark the whole plan accepted from this tree milestone.
