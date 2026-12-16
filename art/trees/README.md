# Custom trees: asset audit and implementation plan

Research and first candidate date: 2026-10-02. Author request: use the downloaded trees, add simple wind,
baby/full-grown forms, and support woodcutters cutting them down; investigate views
and felling directions. **Current work: six-shape `forest_r7`, with the approved
brighter lighting/contrast over R3 materials and 30% larger pines, stronger wind,
four map views and a theme-scoped
runtime.** Check `runtime/installed.json` for
deployment and `runtime/out/tree-audit-*/result.txt` for runtime evidence. Native
foliage palette conversion is not enabled; visual woodcutter/save-load QA remains.
No source download is modified. The initial work made a **Pine 02 growth/wind
candidate**: [review notes](candidates/pine_r1/README.md),
[four growth sizes](review/pine_r1/pine_growth.png),
[four mature-tree views](review/pine_r1/pine_turnaround.png).
The author liked the initial tree and requested stronger wind and felling previews.
The [R2 review](candidates/pine_r2/README.md) now covers four ages × four views with
2.4× wind displacement, a cut-down prototype, capped stumps and initial harvest logs.
The author gave positive approval to the R2 previews on 2026-10-02. The follow-up
below completes native harvest-frame coverage.

The follow-up request extends this work to all three downloaded pine shapes and
all three cypress shapes. The reusable [forest pipeline](FOREST_PIPELINE.md) now
builds the complete 148-state geometry recipe per shape, with native 9/4/2/1
harvest-state coverage. Four-view atlases, ground pivots and model-authored leaf
coverage are staged: **24 atlases / 3,552 frame entries**. See the
[six-tree review](review/forest_r1/README.md) and its generated completion report.
The author liked that pass and requested deployment and more wind. `forest_r2`
adds 1.9× primary displacement plus crown response. All earlier files are preserved.
The R3 follow-up applies the author's 2026-10-03 approval of **30% larger pines**
to all three shapes and every lifecycle state. Cypress scale is unchanged.
All six trees receive the reviewed brighter leaf material with mild textured
reflections, authored on the 3D models and rendered afresh. See the
[R3 recipe](FOREST_PIPELINE.md#approved-larger-pines-and-brighter-foliage-forest_r3)
and [runtime checklist](../../runtime/TEST.md). R2 remains preserved under its
[historical review](review/forest_r2/README.md).

The R7 follow-up preserves those source models/materials and uses the approved
lighting-only refinement across every growth/wind/fall/harvest/helper state.
Its batch exporter isolates local area fills per age so the production layout
matches the reviewed lighting. See [the lighting recipe](../terrain/review/contrast_r7/README.md)
and [forest pipeline](FOREST_PIPELINE.md). Current deployment and test outcomes
are always recorded in [runtime readiness](../../runtime/READINESS.md).

This belongs to `shcde-landscape-themes`. The Byzantine unit checkout is a reference
for art procedures, not the deployment destination for this work.

## Recommended scope

Use the existing per-map Byzantine theme and the native vegetation simulation.
The confirmed plan in [DESIGN.md](../../DESIGN.md) replaces coconut palm with pine
and slender palm with cypress while retaining olives, date palms and shrubs.
That keeps woodcutter targeting, chopping, growth, resource collection and tree
placement on the established native path.

Start with **one pine shape through the complete life cycle**. Inspect it in 3D
and at sprite size before making every variant. Then apply the same pipeline to
cypress. Additional species alongside all vanilla species are a separate extension,
described below; a theme replacement does not implement that feature.

## Downloaded assets: measured, not assumed

Original files remain in `C:/Users/danjo/Downloads`.

| Source | Audit result | Work needed |
|---|---|---|
| `Pine.blend`, also `Pine.obj` and `Pine.mtl`; maps in `Texture.rar` | Three tree shapes, 491,301 polygons across their geometry. Bark, branch-cap and four foliage groups are separate. No actions, armature, vertex groups or shape keys. Scene includes a backdrop and cameras. | Relink the existing Blender material images; they are unpacked and currently point outside Downloads. Isolate one tree, normalize parent transforms/root origin, add wind controls and a cut trunk. |
| `New_Plant+Mediterranean_Italian+Cypress+Tree+corona+fbx.rar` plus `...+Map.rar` | Three tree meshes, 1,030,441 polygons total. Heights approximately 6.85, 5.95 and 9.14 Blender world units after import. Each mesh contains trunk/leaf material slots. No rig or weights. The three imported actions contain only frame 1, so are not usable wind animations. | Rebuild Corona materials as Blender materials using supplied maps; import warns that Corona material links are ignored. Separate/label structural parts and add deformation weights. |

These are tree **shape variants**, not a supplied sapling-to-adult animation set.
High polygon counts are mainly an offline rendering cost: the game will use sprites.
Do not decimate leaf cards indiscriminately or duplicate these sources for each age.
Pine parent meshes have 0.01 scales; imported dimensions are not a ready game scale.
The cap meshes extend up the branches; their names do not establish that a usable
cut-stump mesh is supplied.

Local reproducible measurements: [pine audit](research/pine_audit.json),
[cypress audit](research/cypress_audit.json), [audit script](research/audit_model.py).
Hashes are stored in those reports. The initial audit unpacked only the Cypress
FBX. The subsequent forest pass also restored its supplied maps under ignored
`_work/cypress/Map` and rendered all six shapes; source downloads remain unchanged.

### Provenance

- Pine: [Trio of Large Pine Trees](https://www.cgtrader.com/free-3d-models/plant/conifer/trio-of-large-pine-trees),
  philogixstudio. This listing does not establish that the species is Aleppo pine;
  inspect its crown against the intended Mediterranean look before approving it.
- Cypress: [New Plant Mediterranean Italian Cypress Tree](https://www.cgtrader.com/free-3d-models/plant/conifer/new-plant-mediterranean-italian-cypress-tree),
  PANDORA-Land. Catalog model 4327904 matches the downloaded asset provenance.
- Both listings display **Royalty Free License (no AI)**, not CC0. Record the user's
  acquisition/license with the eventual release. CGTrader's [terms](https://www.cgtrader.com/pages/terms-and-conditions)
  §21A cover incorporated rendered/game use and restrict raw asset redistribution;
  §21B prohibits machine-learning/training use. Keep models/textures private and
  distribute the finished mod's required art, not a reusable source-model pack.
  This plan uses ordinary Blender rendering, not image-to-image generation.

## What the installed game actually contains

Verified against local managed source, extracted sprites and the native DLL. The
SE checkout is `f8d51730fcb54b25af43d3c9348d57db058e077f`; the installed DLL is
SHCDESE 2.12.0, build `58be076e...`. Its XML also documents the vegetation API and
growth/damage/felling events. These are different commits: recheck signatures when
implementing. Native DLL SHA-256:
`fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2`.

- `resources.assets` contains **148 sprites per timber-tree group**, numbered
  **0–147**, at 64 pixels per Unity unit. `spriteLoader`'s `147` argument is not a
  reliable count: its loader looks beyond that bound. Do not omit the last sprite.
- There are **seven native growth states**, but only **four standing size families**.
  Native handlers map stage 0 to the smallest family, 1 to young, 2 to medium,
  and 3/4 to full size. Later life-cycle states are not additional taller models.
- `r_IsFelled` is a state, not simply a Boolean. The inspected handler distinguishes
  0 (standing), 1 (falling) and 2 (felled/resource collection).
- Standing tree animation uses 25 poses. Normal playback traverses a 59-step
  forward/backward sequence with repeated end poses; gust playback takes 25 steps
  through alternate poses and back. The game supplies the timing; do not export a
  25-frame closed loop and assume it plays straight through.
- Larger-tree falls use eight distinct poses, each held twice in the native table;
  the smallest falls use six, each held twice. Subsequent pictures depict progressive
  removal of foliage/trunk as timber is harvested, not continued falling.
- The stock sheets include a withered-looking tree and a cutaway/stump helper.
  Their full trigger conditions still need a runtime trace; replace those pictures
  too so no palm appears in an exceptional state.

### Art contract: zero-based sprite suffixes

The following boundaries agree with the extracted pictures and the inspected native
offsets. Timing in seconds and exceptional-state routing have **not** been tested
in a running game.

| Size/state | Wind poses | Fall poses | Felled / harvesting art |
|---|---|---|---|
| Full grown | 0–24 | 100–107 | 108–116 |
| Medium | 25–49 | 117–124 | 125–128 |
| Young | 50–74 | 129–136 | 137–138 |
| Sapling | 75–99 | 139–144 | 145 |
| Exceptional helpers | — | — | 146 withered-looking standing tree; 147 cutaway/stump |

Names are misleading: these are inherited Stronghold names, not botanical IDs.
The extracted `tree_birch` (GM 29) is the short fan/coconut-type palm; `tree_pine`
(GM 30) is the slender palm. Proposed theme art therefore routes **pine artwork to
`tree_birch`**, and **cypress artwork to `tree_pine`**. Native vegetation IDs and
GM graphic IDs are separate namespaces; do not derive the mapping from enum names.
Confirm the editor brush-to-GM pairing during the first in-game test.

Local-only contact sheets and frame/pivot metadata are in
`research/native_reference/`. They contain Firefly reference pixels and are ignored
by Git. The art exported for the mod must be newly rendered pixels.

## Views and chopping directions

The stock art has **one felling sequence per size, not eight directional sequences
like a troop**. The inspected tree frame selector uses age, wind, fall progress and
resource state; it does not select an eight-direction fall block. A woodcutter's
approach direction does not by itself require another tree animation.

First match that native contract, with a rooted trunk, a sensible fall and a stump.
Review the model from front/back/sides, and test the final sprites with woodcutters
approaching from different sides and through every supported map-view rotation.
Those review angles are distinct from shipping a directional sprite set.

If we want a tree to fall **away from the particular woodcutter** in world space,
we can render additional azimuths from the same 3D action. Selecting/persisting that
direction, relating it to camera rotation, and replacing the displayed tree frame
requires a custom visual router. The current SE fell event exposes tree/global IDs,
not a documented felling direction. Treat this as a later prototype, not existing
capability. Do not mirror a lit sprite to fake the opposite fall: it reverses lighting.

## Proposed art preparation and animation

1. **Materials and reference scale.** Relink Pine images by filename from `Texture.rar`.
   For Cypress, connect diffuse, normal and opacity maps explicitly; invert gloss
   for roughness where needed. Colour maps use colour space conversion, normal,
   gloss/roughness and opacity maps use Non-Color. Check transparent leaf cards
   against both dark and light backgrounds and avoid white fringes. Keep originals
   immutable and use one candidate scene per species.
2. **Named tree structure.** Use `ROOT_GROUND`, `CUT_HINGE`, `STUMP`, `TRUNK`,
   `CROWN`, `BRANCH_*`, `LEAVES_*`, and an explicit `GROUND_CONTACT` marker. Keep
   trunk/leaf material separation. Store species, age, variation, cut height, wind
   excursion and camera calibration in a manifest rather than inferring names.
3. **Growth shapes.** Make sapling, young, medium and mature forms. Use stage-specific
   trunk thickness, crown height and branch density, not only a uniformly shrunken
   adult. The sapling needs an appropriate low crown, not a tiny old trunk. Age
   transitions must retain the same root/pivot. The three source shapes can become
   later visual variants; they do not replace this growth work.
4. **Wind.** Pin the root and lower trunk, allow gentle upper-trunk bend and smaller
   branch motion. For the native path, author 25 continuous deformation poses along
   an excursion, then preview them in **both native playback orders**. Avoid a rigid
   whole-tree rocking motion, leaf-card stretching, and tiny high-frequency flicker.
   A fuller custom loop/phase system is optional future work, not needed for the MVP.
5. **Cut and fall.** Split/cap the trunk at an axe-height hinge and create the stump's
   exposed wood face. Animate the upper tree tipping with acceleration and a small
   crown settle; roots/stump stay fixed. Sample the action into the native eight/six
   poses and native held-frame timing. Make progressively shortened/debranched logs
   for the resource states. Check worker overlap and contact with the fallen trunk.
   A visible notch while the standing tree is being chopped is optional: the stock
   standing frames have no separate chopping-damage family. Adding a per-hit notch
   needs another visual state, not just a changed falling frame.
6. **Camera, light and shadows.** Start from this project's orthographic 30° elevation,
   45° azimuth calibration ([ground guide](../../docs/ground_render.md)); compare
   tree scale and trunk-foot alignment to local native references. The 64 PPU game
   metadata and Blender world-to-pixel render scale are not interchangeable.
   Preserve one root anchor through wind/fall/harvest; crop with explicit pivot
   offsets instead of centering each frame. Render larger then downsample once.
   Match foliage contrast and sun direction to the ground. Audit how native trees
   receive/cast their shadows before deciding whether to bake or route ours; no
   tree-shadow implementation has been verified yet.
7. **Review gate.** Small GIFs using the real native frame order, a true-size sheet
   and enlarged details first. Review one complete pine before rendering all shapes,
   cypress or extra directions. Approve shape/wind/fall independently of integration.

The structural wind approach follows the human-authored technical methods in
[GPU Gems 3, chapter 6](https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-6-gpu-generated-procedural-wind-animations-trees)
and [chapter 16](https://developer.nvidia.com/gpugems/gpugems3/part-iii-rendering/chapter-16-vegetation-procedural-animation-and-shading-crysis).
Those describe trunk/branch hierarchies, stiffness weighting and separate detail
motion. **Applying them offline in Blender and sampling into SHCDE's pose tables is
our offline adaptation**, now implemented in the tree candidates; this is not a
published or validated SHCDE runtime integration.

## Runtime integration

Version 0.2.0 adds separate `TreeArt.cs` / `TreeSwap.cs` components alongside the
ground-specific `ThemeArt.cs`, `TileSwap.cs` and `ThemeApplier.cs`. They load private
atlases, refresh tree pixies, handle editor ghosts, select views from map rotation
and select a stable shape from logical map coordinates. Existing theme persistence
also controls trees. The checklist below records the integration requirements.

For the theme version:

- Add a tree-specific manifest/loader and reversible render mapping for GM 29/30.
  Use complete groups and fail visibly on missing frames; a half-pine/half-palm
  tree is not an acceptable successful load.
- Route the sprite **and its material/mask** while `ThemeState.Themed` is true.
  `SpriteMapping.SetBodySprite` is the common rendering point; `getBodyImage` uses
  `image - 1` for these GM files. Normal tree updates are the `addUpdatePixie` path.
  Do not assume the similarly named `addUpdateOrg` is the right hook without tracing.
- Preserve transparency, sorting, selection/cutaway behaviour and source GM/image
  metadata. Repaint already-visible tree renderers on theme toggle; a tilemap refresh
  alone does not refresh them. Cover editor placement previews as well as live trees.
- Foliage uses `Unlit/Foliage`, a mask and foliage palettes, not player team colours.
  If using that shader, render a **new foliage mask** aligned to the new atlas. The
  stock mask's UV layout cannot be reused for new pixels. A plain-material visual
  prototype is possible, but is not completion of the foliage-variation feature.
- Keep native growth/chop/resource logic, yields, propagation, pathfinding and sound
  timing. Reuse `ThemeState`'s map/save persistence and unloading reset. Do not alter
  global growth tables or replace woodcutter AI to obtain an art-only reskin.
- Test compatibility with existing asset overrides, map unload/reload and switching
  back to Desert. The intended effect is theme-scoped, not a permanent global swap.

SE's [asset API guide](../../../shcde-script-extender/docs/guides/asset-api.md)
documents tree sprites/atlas overrides and the Foliage material. Its startup atlas
override mechanism is useful reference, but a global override by itself does not
provide the reversible per-map theme behaviour.

For **additional independently placeable species**, later: use native timber-tree
carriers plus per-tree custom identity, an editor picker, per-instance render routing,
growth/offspring inheritance and save/load support. Key identity with validated global
IDs, not reusable array slots alone. No public unlimited-species registry was found
in the inspected API. This broader feature is feasible to prototype but unproven;
do not conflate it with the simpler theme implementation.

## Work queue and verification coverage

| ID | Task | Status |
|---|---|---|
| TREE-01 | Inventory assets, audit Blender imports, extract native references and inspect animation tables | Complete, read-only evidence saved |
| TREE-02 | Restore materials; select and calibrate one pine candidate | R1 received positive author feedback; game-scale validation remains |
| TREE-03 | Sapling/young/medium/full-grown geometry | All six shapes have four sizes and four review views; saved-scene geometry checks pass |
| TREE-04 | Wind poses, preview normal/gust timing | Forest R2 adds 1.9× primary displacement over the approved forest pass plus lateral crown response; native playback order retained |
| TREE-05 | Felling, stump and harvest stages; review from several sides | All six have capped stumps, checked falls, gradual crown removal and shortening logs; full native 9/4/2/1 state sets prepared for author review |
| TREE-06 | Sprite pivots, foliage masks, shadows and full 148-frame coverage | 24 atlases / 3,552 frames packaged with checked pivots. Plain colours; native foliage palette conversion remains separate. No new baked ground-shadow layer |
| TREE-07 | Theme-aware tree loader/render refresh, editor ghost and save/load test | Runtime 0.2.0 installed; headless placement/Org draw/ghost/all views/theme reversal PASS at `runtime/out/tree-audit-20261002-173007`; visual save/load QA remains |
| TREE-08 | In-game woodcutters from multiple approach directions, view rotations, growth and regrowth | Pending |
| TREE-09 | Cypress conversion | All three source shapes rendered, packaged and included in installed theme; visual in-game review remains |
| TREE-10 | Optional multiple fall directions / independently placeable species | Research extension only |

Runtime 0.2.0 installs the six-shape forest in the existing Byzantine theme. The
installation manifest records hashes and rollback location. Numeric checks prove
frame coverage, packing, fixed roots/stumps and ground clearance; headless runtime
results are recorded separately. Visual gameplay review remains required. Source
downloads are unchanged. No global Override folders are used. Follow
[FOREST_PIPELINE.md](FOREST_PIPELINE.md) to reproduce the complete package.

## Reproducing this audit

Run from the repository root. Use headless Blender, with script auto-execution
disabled for downloaded blends:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' --background --disable-autoexec -t 2 --python art/trees/research/audit_model.py -- 'C:\Users\danjo\Downloads\Pine.blend' art/trees/research/pine_audit.json
# Audit the extracted Cypress FBX with the same command and its own output path.
```

`research/extract_native_trees.py RESOURCES_ASSETS OUTPUT_DIR` requires a compatible
Python/UnityPy/Pillow installation. `UNITYPY_DEPS` can select an existing dependency
directory. It reads the installed assets, writes only local contact sheets and
numeric frame metadata; use ignored `research/native_reference` as the output.
The contact sheet's 21-column arrangement is arbitrary, not animation grouping.

`research/inspect_native_tables.py DLL OUTPUT_JSON` uses Python's standard library
and rejects a native binary with a different SHA-256. Its checked-in
[table report](research/native_tables.json) stores frame ordering, not game pixels.
Handler inspection used VS `dumpbin /disasm /range:0x180105d70,0x180106430` on that
same DLL. These addresses are research references, not portable patch offsets.

Relevant local code evidence: `GameVegetationManagerAPI.cs`, `GameVegetation.cs`,
`TreeGrowthStage.cs`, `VegetationType.cs`, `BulkVegetationDetours.cs`,
`VegetationR3EventHooks.cs`; managed `spriteLoader.cs`, `SpriteMapping.cs`,
`GameMap.cs`; native growth `0x180108320`, tick `0x180108800`, species handlers
`0x180105d70` and `0x1801060d0`. Follow through exceptional/dead/cutaway and shadow
rendering during TREE-06/08 rather than guessing their triggers.
