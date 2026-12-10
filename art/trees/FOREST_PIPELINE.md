# Pine and cypress lifecycle pipeline

Current candidate round: `forest_r3`, 2026-10-03 (preserves `forest_r1` and `forest_r2`). Scope: all **three pine shapes and three cypress
shapes** found in the author's downloads. Olives, date palms and shrubs are still
retained from the game under the existing theme design. This does not invent other
species or change their gameplay.

## Review and export locations

The paths below describe the original lifecycle pass. Substitute `forest_r2` for
the stronger-wind pass. Actual deployment is tracked in `runtime/installed.json`.

- `review/forest_r1/<tree>/`: growth sheet, normal/gust wind GIFs, native-pose fall
  GIF, harvesting GIF, all nine mature harvest states, and validation reports.
- `candidates/forest_r1/<tree>/lifecycle.blend`: packed editable local scene.
- `candidates/forest_r1/<tree>/manifest.json`: source hash, growth/cut/landing
  measurements, harvest recipes, and all 148 zero-based native frame identities.
- `staging/forest_r1/<tree>/view<angle>/<gm>/`: candidate colour atlas, frame
  rectangles/ground pivots, and an aligned leaf-coverage atlas.
- `staging/forest_r1/<tree>/checks.json`: packing checks for all four views.

`tree` is `pine01`, `pine02`, `pine03`, `cypress01`, `cypress02` or `cypress03`.
Angles are 45, 135, 225 and 315 degrees. Each view has 148 native frame identities:
**592 frames per shape, 3,552 across the six shapes** when the export run completes.
Do not treat that expected count as proof of completed files: verify the reports.

## What is carried forward

The approved Pine 02 R1/R2 files are preserved. Pine 02's new scene is derived from
the hash-checked R1 baseline and applies the approved 2.4× wind displacement. The
other pines use the same material treatment, juvenile crown adjustment and wind.
The Cypress FBX needs its Corona materials rebuilt from the provided diffuse,
normal, gloss and opacity maps. No source texture is painted or AI-generated.

Cypress retains the pack's different adult heights (approximately 6.85, 5.95 and
9.14 world units). Pines use the approved 6.6-unit adult calibration with their
different source silhouettes. Four ages use height factors .38/.60/.80/1 and
width factors .42/.62/.82/1. Young cypresses inherit the source's low crown; their
growth models are artistic age approximations, not botanical growth simulations.

Source provenance and licensing remain in [README.md](README.md). Source blends,
FBX files and packed scenes are local-only. Release only the incorporated mod art,
not a redistributable source-model pack.

## Geometry and motion rules

- Identify parts by `growth_stage`, `role`, and `tree_mode` properties, not screen
  position. `ROOT_GROUND` and `CUT_HINGE` have separate jobs.
- Wind applies one continuous displacement field to connected bark/caps/leaf
  geometry and leaves the bottom 10% fixed. There are 25 excursion poses, with
  native normal/gust playback order. They are not 25 frames of a closed loop.
- A real plane cut creates the stump and exposed wood cap. The upper tree pivots
  with acceleration, recoil and settling. Pine uses the approved rigid-crown
  contact approach.
- Cypress foliage starts very low. Rigid collision alone stops it around 55–60°,
  which leaves it visibly upright. Its fall instead reaches 82° and a corrective
  shape key compresses the contacting crown underside against the ground. One
  continuous correction field acts on bark and foliage. This is authored contact
  correction, not a physics simulation. Per-pose checks must include the evaluated
  shape-key geometry, not only the original mesh and object transform.
- Mature harvesting has nine states: full fallen tree, progressively cut crown,
  bare trunk, shorter remaining sections, and stump. Medium has four states,
  young two, sapling one. Match state count to the native manifest, not to the
  nine-panel review strip's holds for smaller trees.
- Remove whole connected leaf cards/fronds at an irregular, deterministic height
  threshold. Do not plane-cut dense foliage: that makes the ends look like trimmed
  hedges. Decreasing the threshold removes a nested set of clusters; retained
  fronds keep their original geometry and textures.
- The real connected stem reaching the root is retained for bare logs. Remove
  disconnected source branches, then cut/cap at the required remaining length.
  Logs settle on their own geometry when the supporting crown is gone.
- A separately shaded withered-looking model and stump cover native suffixes
  146/147. Their exact gameplay triggers still require runtime validation.

## Rendering and anchors

Use headless Blender 4.4, Cycles, fixed sampling seed and OptiX denoising when
available. Keep the same sky/sun as the approved pine. Camera elevation is 30°.
Review rows are 2,048×768 with four 512-pixel age cells. The 45.25-unit camera width
gives approximately 45.26 rendered pixels per Blender metre, matching the ground
pipeline's projection. Native Unity sprite metadata remains 64 pixels per unit.

The four azimuths orbit the camera around the tree, with world lighting unchanged.
The runtime selects them from North/East/South/West map rotation, respectively.
These are not random orientations under a fixed camera. Shape selection uses
logical map coordinates, independently of camera rotation.

The falling review camera shifts toward the centre of each tree's fall envelope.
Use the tree's own mature height, not a constant offset for every species. An
offset that fits the fallen crown can clip the upright crown in the first frame.
Verify **every cell** through the full fall, not just the outer sheet and final pose.

Record the projected ground root per cell/per render. Crops include that anchor
even when transparent. The atlas packer converts the crop's root to a normalized
bottom-left pivot. Do not centre each cropped image independently. Atlas rects
are also bottom-left coordinates; packing is checked by reopening and comparing
every extracted rectangle pixel-for-pixel with its input.

### Animation evaluation trap

Setting a keyed property manually while leaving its action bound is insufficient:
Blender may restore the action's scene-frame value during rendering. The render
helper caches each action's samples, disables its bindings **only in the temporary
render session**, then applies explicit samples per age. Assertions after rendering
confirm the requested wind, hinge rotation and ground-correction values survived.
The editable saved scene retains its actions.

### Leaf coverage and game materials

The `LEAF_COVERAGE` AOV is authored on the 3D materials: white for live foliage,
black for bark, cut wood and withered foliage, with matching alpha. This is a
semantic coverage pass. It has not yet been proven equivalent to the native
Foliage shader's palette-mask channels. Consequently:

- Candidate atlas JSON explicitly selects `Plain` to preserve rendered colours.
- Coverage is named `atlas_leaf_coverage.png`, **not** `atlas_m.png`; do not silently
  activate an unverified mask in-game.
- Native foliage palette conversion remains a separate verification step.
- Native extracted tree sprites have no baked ground-shadow layer, and their
  native `GameMap.addUpdateOrg` path draws a single body renderer. We follow that
  convention; self-shading is in the render. No new ground-shadow system is claimed.

## Reproduce

Use `C:\Program Files\Blender Foundation\Blender 4.4\blender.exe` with
`--background --disable-autoexec --python-exit-code 1 -t 2 --python SCRIPT -- ARGS`.
Run from this repository's root:

1. Extract the downloaded Cypress Map archive to `art/trees/_work/cypress`, retaining
   `Map/`. Its FBX is already extracted there. Pine maps remain in `_work/pine/Texture`.
2. `build_pine_candidate.py --variant 1 --out pine01_base --no-render`, and likewise
   variant 3. Pine 02 reuses the approved R1 scene, so do not rebuild over R1.
3. `build_cypress_candidate.py --variant N` for 1, 2 and 3.
4. `build_tree_lifecycle.py --tree NAME` for all six names.
5. `check_forest_lifecycle.py` checks all six saved scenes. It checks every standing
   pose, every authored fall pose, every harvest mesh state and exact 148-ID coverage.
6. `render_forest_review.py --tree NAME --pilot` for a small material/pose review;
   omit `--pilot` for the full set. Keep one GPU rendering process at a time.
7. With ordinary Python/Pillow: `pack_forest.py --tree NAME` and
   `compose_forest_review.py --tree NAME`.
8. `finish_forest_review.py` verifies all six saved scenes and exported atlas
   hashes, then builds the shared preview index and same-scale comparison.

Once the lifecycle scenes exist, `art/trees/stage_forest.ps1` runs steps 5–8 in
sequence. Use `-Tree cypress01,cypress02,cypress03` for a subset, or `-SkipRender`
to rebuild atlas/review outputs from existing renders. `-Blender` and `-Python`
can point at another installation; Python needs Pillow, Blender supplies NumPy.
Run it only after the current rendering process finishes. It does not create
new sources, delete stale frames, install files, or launch the game.

Raw renders are reusable intermediates and ignored by Git. After changing geometry,
lighting or pose evaluation, invalidate the affected render files before rerunning;
do not combine old and new frames. Staging is also ignored. Keep compact review
artifacts, scripts, manifests and checks. Do not keep repeated raw export copies.

## Stronger wind and theme integration (`forest_r2`)

1. Headless Blender: `strengthen_forest_wind.py` reads all six hash-checked R1
   scenes, multiplies primary wind displacement by **1.9**, and adds continuous
   lateral crown response. The bottom 10% stays fixed. Every structural mesh uses
   the same field; leaves are not shaken separately from branches.
2. This writes new R2 scenes. It reuses only unchanged fall, harvest and helper
   renders. Never reuse old wind rows. Withered helpers retain a neutral pose.
3. Run `stage_forest.ps1 -Round forest_r2` to check geometry, render, pack and
   compose reviews. The previously documented Blender/Python paths apply.
4. Run ordinary Python `package_theme_trees.py`. It validates scene/export hashes
   and writes **24 colour atlases and 3,552 rows** to
   `build/themes/byzantine/trees/`. No leaf mask is activated. No source model is
   copied into the game package.
5. With the game closed, run `runtime/install.ps1 -Art real`. It rebuilds the DLL,
   hash-checks every installed file, and moves the earlier plugin to a timestamped
   workspace backup. A second process check protects the actual file swap.
6. `runtime/test-trees-headless.ps1` runs an opt-in disposable-map audit without a
   game window or a Steam `-applaunch` command. It requires Steam already running,
   refuses existing games, and saves only new test maps in its timestamped
   workspace output directory. `-Scope Theme` exercises per-map persistence;
   the default `-Scope Trees` additionally probes native harvesting/growth.
   See `runtime/TEST.md` for actual executed results.

`TreeArt.cs` loads private sprites. `TreeSwap.cs` covers the `GameMap` Org/Fly/Pixie
draw paths and `SpriteMapping.SetBodySprite`; it never changes `gmSprites` or registers global
replacements. Every native frame has custom art, including stump/helpers. Native
wind timing, growth, felling, resource collection and pathfinding are retained.
Native gust playback crosses the same 25 poses faster; stronger geometry affects
normal wind and gust together.

**Runtime evidence, not a naming assumption:** the successful 2026-10-02 headless
run observed all actual placed trees as `Org`, not `Pixie`. A Pixie-only hook
compiled and loaded art but did not route placed trees. Always inspect the actual
native draw path with a disposable-map test before calling integration complete.
The successful run is `runtime/out/tree-audit-20261002-173007`; it checked 48 native
placements, all views, all frame IDs through Org/editor drawing, alpha, stable
shape identity, theme reversal and unchanged stock GM sprites. Fly/Pixie fallback
routes are defensive compatibility paths, not separately proven tree lifecycles.

Stock GM29 coconut/fan palms become three pines; GM30 slender palms become three
cypresses. A hash of GM and logical map X/Y keeps the same shape through redraw,
rotation and reload. Editor ghosts use a representative shape; placement picks
the persistent shape from the placed coordinates.

Desert restores native sprites/materials. Maps without theme metadata stay native.
Per-map load isolation was fixed in runtime 0.2.2. Theme metadata belongs to the
saved map in every game mode, not to the editor session. Fresh and unmarked maps
default to Desert. See `runtime/READINESS.md` for the regression evidence.

Installed state is authoritative in `runtime/installed.json`; audit results are in
`runtime/out/tree-audit-*/result.txt`. A technical audit is not a visual woodcutter
or save/load playthrough: those remain on the in-game review checklist.

## Approved larger pines and brighter foliage (`forest_r3`)

On 2026-10-03 the author chose **30% larger pines** from the size comparison.
`build_forest_r3.py` derives six new scenes from hash-checked R2 files. Pine mesh
coordinates, shape keys and object translations are scaled uniformly by 1.3;
hinge/cut/height measurements scale with them. Cypress size stays unchanged.
This applies to all ages and all standing/fall/harvest/helper states. Camera,
lighting, frame mapping, motion timing and pixels-per-unit are unchanged.

`foliage_materials.py` is the shared 3D material recipe matching the reviewed
preview: saturation 1.3, linear value 1.5, textured roughness 0.30–0.55, restrained
coat/specular and reduced subsurface. Bark and withered foliage are excluded.
All affected frames are rendered afresh; old wind/fall frames are not mixed in.

1. Headless Blender: `build_forest_r3.py` (all six, or tree names after `--`).
2. `stage_forest.ps1 -Round forest_r3`: saved-scene geometry checks, full renders,
   atlas packing with clipping/anchor checks, and review composition.
3. Ordinary Python: `package_theme_trees.py --round forest_r3`.
4. With SHCDE closed, `runtime/install.ps1 -Art real`, then the appropriate
   windowless audit from `runtime/TEST.md`. Inspect actual result files.

All previous source scenes and the prior installed package remain recoverable.
`runtime/installed.json` and READINESS.md, not this recipe, establish deployment.

## Approved light/contrast refinement (`forest_r7`)

R7 uses the material and geometry from R3, with the reviewed lighting recipe in
`art/terrain/review/contrast_r7/tree_lighting_recipe.json`. The builder checks
source hashes and verifies material graphs have not changed. No native scenes
are overwritten, and no post-render tree colour filter is applied.

1. Headless Blender: `build_forest_r7.py`, creating six new saved scenes.
2. Optional first production check: `render_forest_review.py -- --round forest_r7
   --tree pine02 --verify-pose` (arguments after Blender's `--`). This renders
   wind pose 13 at 45/225 degrees; it does not emit full-export metadata.
3. `stage_forest.ps1 -Round forest_r7`: all geometry, full lifecycle rendering,
   packing and combined checks. Run ordinary Python
   `tools/check_r7_production.py` from the repository root to compare all 3,552
   frame poses/sizes/pivots with R3 and six lighting views with approved R7.
   Then `art/trees/package_theme_trees.py --round forest_r7`.
4. Package the matching reviewed ground/olive colours with
   `tools/package_selected_terrain.py --tone approved_r7`.
5. With the game closed, install and audit as documented above.

**Area-light batch isolation matters.** Single-tree reviews keep the model at
the origin. The exporter places four ages in separate camera columns, so each
age needs its own translated copy of each `tree_local_fill` area lamp. Copies
follow the age's layout offset but retain world orientation. Cycles light and
shadow linking restrict each copy to that age's meshes. Sun/world remain global.
Without this, the outer columns receive a different exposure from the preview.
This setup is made only in the render session, not saved back into the scenes.

The initial production pilot matched approved mature-pine mean luminance to
within 1% in both views, with no geometry change. Minor pixel differences reflect
production sampling/denoising and subpixel column positioning. Its comparison
and measurements are under `work/landscape_tone_r7/production_pilot_*`.
