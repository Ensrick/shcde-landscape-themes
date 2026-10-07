# Greek tree mixing installed - 2026-10-07

**INSTALLED, QA pending.** LandscapeThemes0.3.1 from source commit
b4ac1bc3d803599a8fb0339f876b86a077f7b84f. Authority:
`../../runtime/out/mixed-trees-r2-installed.json` (generated receipt).

14 patch files verified against committed-source build/export;2800 existing
LandscapeThemes files unchanged, including ground/building/pine/cypress/olive
art.1149 other-plugin file stat entries unchanged across installation; no other
plugin file written. No game launch or desktop input. Backup:
`../../backups/mixed-trees-20261007-160752/plugins/LandscapeThemes`.

Editor: select **Trees: Greek**, then native **date-palm** placement for oak.
Switch **Trees: Desert** to place the native palm beside it. Same logic permits
mixing the existing Greek/native pine, cypress and olive choices on either map
style. Menu selection applies only to future placements. Existing unmarked palms
retain their original appearance; new Greek date-palm placements become oak.
The separate **Ground** button retains the installed map-wide terrain setting;
per-cell ground/building painting remains open in L-18, not implemented here.

The complete R3 oak has592 native images plus784 extra private fall images.
Native tree IDs, fall tables and economy remain authoritative. Dense visuals
trail observed native phase by at most one phase; the simulation-aware render
clock freezes on pause and never delays native harvesting. At a loaded mid-fall
state, the visual resumes from the observed native phase, not a saved wall timer.
Preview approval and offline timing checks don't establish live animation quality.

## Author testing, in order

1. Trees: Greek -> date palm: ghost and placed tree should both be oak.
2. Trees: Desert -> date palm: place a palm beside it; the oak must stay oak.
3. Rotate all4 map views; check roots, scale, shadows and all growth sizes.
4. Save/reload in the editor, then load the map in Skirmish: both styles persist.
5. Cut oak: gentler springy fall, canopy/timber reduction, logs and rooted stump.
 Pause/resume and change game speed while it falls; check no snap into harvesting.
6. Let trees spread with the opposite menu selected: child should keep parent style.
7. Delete/replant, mirrors and native undo/redo/copy-paste. Those editor operations
 remain uncertified by offline native hooks; report any style loss.

23 palette/playback checks,7 installed metadata bindings,0 build warnings/errors.
Export validates592+784 crops, pivots and atlas hashes;464 unchanged R1 images.
All4 endpoint RGBA sheets exact;97 reopened quarter-pose ground checks pass.
Source/licence/attribution: Jagobo Animated Oak Trees, CC BY4.0, retained in
CREDITS and the release's shipped tree CREDITS.txt. No new third-party input.

Previous installed ground0.2.7 receipt remains historical. GroundR8 and other
pending appearance proposals were not included in this tree-only patch.
