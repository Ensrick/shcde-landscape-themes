# Oak authored wind R4 — review candidate

Author direction, 2026-10-08: “the animation it came with isn't useful.
We should do our own to match the ones we have”. Also retain all three source
tree shapes rather than repeatedly placing the first.

This round changes standing wind on the first oak only. It is a separate
PROPOSED scene; no production sprite export, runtime rebuild or installation.
The installed version remains 0.4.2, receipt
`runtime/out/tree-repair-r5-installed.json`, source `6bf5088`.

## Method

Use the existing pine/cypress forest field: a quadratic bend above the fixed
bottom 10%, applied continuously to wood and leaves; primary bend plus a small
cross-direction crown response. Scale the primary excursion relative to tree
height, calibrated to the R7 pine. Replace every standing SOURCE_WIND key;
standing motion no longer samples Jagobo's action. This is authored analytic
deformation, not a claimed physics simulation.

The four growth stages use 25 excursion poses. Native normal and gust tables
walk out and back through those poses; they are not 25 frames of a closed loop.
Render all four map rotations at the same native camera and pixel scale.
GIF playback uses those tables with illustrative 100 ms steps; actual native
timing is not established by a GIF.

## Protected baseline

Hash-checked approved R3 scene:
`work/kermes_oak_r3/lifecycle.blend`, SHA-256
`2458cf253300e56dd1fbb4ce8bf740481729df6135a63a6ca583a72947ae5fd8`.

Keep standing Basis geometry, topology, UVs, original packed maps, material
networks, world/light settings, scale, growth geometry, complete fall actions,
contact corrections, stumps and harvest states unchanged. Standing data is
copied before key replacement so shared helper geometry cannot inherit it.
Approved R3 fall still retains its historical source-derived branch rebound;
this round does not claim to replace all donor-derived lifecycle motion.

Reopened-scene validation checks protected hashes and evaluated standing
geometry through all 97 quarter poses, root pinning, finite coordinates and
normal/gust traversal. Every rendered pose must also survive Blender's action
reset trap and remain inside its review cell. Render binding, actual export,
in-game speed and visual quality require separate evidence.

## Validation failure retained

The first mutation probe chose the first standing mesh, a leaf mesh whose
lowest vertices are above the pinned root zone. It did not reject a moved leaf
as root drift. The checker stopped; no passing result or install was produced.
The corrected probe selects TRUNK_BRANCHES and explicitly requires pinned
vertices before injecting 1 cm drift. Prior recipe/manifest retained locally
in `work/kermes_oak_wind_r4/failed_root_probe_*`. This was a diagnostic-fixture
defect, not a deformation or installed-game correction.

## Remaining variant delivery (L-26, open)

The registered GLB has three bark/leaf pairs and three skins, but the installed
loader accepts one oak and its dense-fall count is fixed to one. After wind
review, prepare complete four-age/four-view lifecycle banks for the second and
third shapes, with this same authored standing motion and matching fall style.
Update loader/manifest validation and total fall count together; verify stable
coordinate-selected shape across rotation, save/reload, growth and harvesting.
Do not merely duplicate sprites or silently change already placed native trees.

Human animation workbench discovery was run: no oak route or matching Wind
clip exists there. This task uses the dedicated forest lifecycle pipeline.
Jagobo geometry/maps retain CC BY4.0 attribution; original recipes are registered
before execution, with no new external source.

Review verdict pending. User's “It works” confirms new tree placement partially;
it does not close persistence/rotation/growth verification or the variant issue.
