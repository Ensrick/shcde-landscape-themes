# PBR ground workflow — agent entry point

## Bright and lush landscape direction - 2026-10-06

Current author direction is a bright, somewhat lush Greek landscape, not a
uniformly dry theme. Keep approved R3 base ground, use existing Thin/Thick/Oasis
grass beneath forests; no separate woodland-floor tiles. Existing coastal
ground stays. Native type inventory and unapproved appearance suggestions are
in research/terrain_style_inventory_r1.md. Earlier dry-theme descriptions are
historical and do not authorize drying/desaturating vegetation again.

## Darker shared soil R3 - 2026-10-06

Author likes the R2 Thick finish but finds the shared dirt too bright. Current
PROPOSED preview: tools/finish_mediterranean_soil_r3.py; recipe/verification in
research/terrain_soil_r3.md. Keep the R2 contrast/sharpening and vegetation;
use rendered3D cover to darken exposed soil by up to14 image values. Bound
one equal-channel delta to prevent new colour clipping. No new geometry,
plants, textures, tile export, install or whole-package acceptance.

## Stronger native terrain finish R2 - 2026-10-06

Author requested contrast/sharpening stronger than the R1 stronger sample and
slightly darker dirt. PROPOSED full-field finish: tools/finish_mediterranean_terrain_r2.py;
recipe/checks/scale audit: research/terrain_finish_r2.md. Apply one common curve and
alpha-derived non-grass darkening, then bounded native fine/local detail after one
downsample, before cutting tiles. Source geometry/maps remain unchanged. Real
overscan and mixed-neighbour joins are required for production; review fields use
reflected outer boundaries. More plant/rock types and coarser soil detail remain
separate proposed source changes. No export/install or appearance acceptance.

Read this before changing ground art. It consolidates the surviving renderer,
finisher and dated review notes; it does not certify every old output as good.
Author direction and current installed receipts take precedence.

## Current scope, 2026-10-06

**Latest author direction (Rocky R2):** Earth now targets2% grass, Rocky5%,
Thin30%, Thick60%, Oasis90%. The author wants haphazard stone placement,
broader size/shape variation and individual surface texture on all stones and
grass. Some living grass is darker green on Earth/Rocky only. R15 common
Sun12/sky1.65 and the same flat Dirt PBR material remain. See
[Rocky R2](research/mediterranean_rocky_r2.md) for reproduction and source/licence
hashes. Original48-shape stone generator and 4D per-object mineral/blade grain
are applied in3D and rerendered for all five families. Rocky R1 remains a
checkpoint, not current density/art. Continuous-field previews only; native
neighbours/transitions/export/install pending. Older rounds below are history.


**Author's tileset foundation:** one common Mediterranean/Greek soil material
under every ground family, with rocks, grass and other groundcovers layered
over it. Preserve Crusader's terrain-type/building/fertility logic; do not
choose ground colour or cover by elevation. Exposed soil and transitions
share the same underlying material. Retained SH1 DE surfaces are references,
not final independent bases for the new unified tileset. First approve bare
soil, then review overlays one family at a time. Existing installed families
stay untouched while this new baseline is developed.

Earth restart: author's Poly Haven Dirt 4K material, sun-soaked, no grass,
flat geometry. Houses paused. Preserve approved Thin/Thick Scrub and all
installed terrain. No game launch or desktop control. Preview before install.

R1 and R2 appearances are rejected. R3 is a **PROPOSED material review**;
no native sprite package or installation. Do not continue R2 merely because
its repetition/alpha tests passed. Author: "This one was 4k and now it's
looking like a scattered mess of pixels."

Latest candidate: [R5 sunny brightness](research/dirt_sunny_r5.md), PROPOSED,
same R3 source-map4m baseline and R4 light sharpening, with stronger lighting.
Author said R4 "Looks sharp" but wanted more sunny brightness. Original maps
and all rounds remain unchanged. Author approved the R5 bare-soil appearance
on 2026-10-06: "Excellent" (candidate `1a2881d`). No native export, installation
or in-game acceptance. Author now requests existing grass over this dirt at
three densities, starting with warm green. R1 was too dark/small and sparse.
Latest author targets: Thin Scrub30%, Thick Scrub60%, Oasis90%; Earth almost
bare. This supersedes the50/78/90% targets. Author said the R4 colours look
good; retain that base palette and the R2/R3 plant size. [Grass R5](research/mediterranean_grass_r5.md)
adds subtle per-clump light/dark variation on copied 3D shaders and adjusts
Thin/Thick density. A gentle native sharpening comparison is separate and
has not been chosen. The approved R5 soil stays unchanged. Exact coverage,
variation and finishing await author review; no tile export or installation.
Earlier candidates remain preserved.
[Grass R6](research/mediterranean_grass_r6.md) reduced saturation on lighter
clumps and added about8% independently seeded dry-brown plants. Author found
that preview too dark and requested smaller blades. Latest [Grass R7](research/mediterranean_grass_r7.md)
lifts the dry palette and scales plants uniformly to0.85; alpha-based count
calibration retains30/60/90 targets (measured29.85/60.05/90.04%). Living-green
shaders, root prefix/scatter/variant seed, camera/light and soil remain.
R7 remains preserved. Latest [Grass R8](research/mediterranean_grass_r8.md)
halves current R7 plant dimensions as requested and uses four times as many
roots to preserve cover (measured29.77/59.84/90.12%). All plant shaders, soil
and camera/light remain. The larger field uses a NumPy scatter helper and
128-root visibility collections; see the note for reproduction and verified
local performance/probe preservation. Native/source and R7/R8 comparisons
are preserved. Author said R8 "That's good" and requested more grouping only
for Thin/Thick. Latest [Grass R9](research/mediterranean_grass_r9.md) keeps
R8 dimensions/plant shaders and uses smooth periodic weighted patches; measured
30.41/60.19% cover. Earth/Oasis are explicitly copied, byte-identical R8
images. Review boards/checks are ready; author patch-distribution review
pending. No native tile export/install.
Author then requested something between R8 spread and R9 patches. Latest
[Grass R10](research/mediterranean_grass_r10.md) mixes normalized patch
density equally with uniform density; measured30.14/59.91% cover with
intermediate local grouping. Plant size/shaders/soil and exact Earth/Oasis
images are protected. Three-column R8/R10/R9 review is ready; distribution
review pending, no native export/install.
Author clarified more numerous smaller clusters, not broad patches. Latest
[Grass R11](research/mediterranean_grass_r11.md) uses152 non-grid centres
with half-radius clusters; cover29.99/60.12%. Individual plant size/shaders,
soil and exact Earth/Oasis images stay as R8. R10/R11 comparison and source
closeups are ready; distribution review pending, no native export/install.

Current direction supersedes the older brightness protection: the author approved
R11's small-cluster layout ("Great, I think we have it") and requested brighter
lighting on **all** new ground types. [R13](research/mediterranean_grass_r13.md)
re-renders Earth/Thin/Thick/Oasis with one common preset, Sun8 instead of5,
unchanged ambient, shaders, camera and grass transforms. Use that preset for
rocky and future overlays too; do not brighten one family independently.
R13 adds original procedural limestone on all three grasses; the unidentified
legacy CGTrader stones are excluded. 30/60/90 cover and smaller blades/clusters
are preserved. R13 is PROPOSED, awaiting brightness/stone review; no native tile
export/install. Read [asset provenance](ASSET_PROVENANCE.md) and run the preflight
before importing sources. R13 demonstrates the machine-readable source/hash
inventory and final gate. Earlier script entry points need this gate added before
new imported assets are used.

The author rejected R13 stone size and requested different layouts across grass
types. Current [R14](research/mediterranean_grass_r14.md) reduces stone width to
about45%, compresses height and buries the base deeper; separate Thin/Thick/Oasis
stone seeds avoid repeated placement. Keep grass grouping and Sun8 unchanged.
Render soil/grass/stones in one scene and verify occlusion with holdout diagnostic
passes. The diagnostic layers are measurement only, never a sprite compositing
method. R14 is PROPOSED pending review; no native tile export/install.

The author approved R14's pebble integration and requested additions plus brighter
sunlight. [R15](research/mediterranean_grass_r15.md) preserves every original stone,
appends128 mixed-size pebbles per family (192 total) and uses common Sun12 across
Earth/Thin/Thick/Oasis. Added stones remain low with a3.5cm exposed-height cap;
grass size/coverage/scatter/shaders stay unchanged. Use the R15 shared preset for
future ground families too. R15 is PROPOSED pending review, no native export/install.

## What already existed, and where we departed

The method was recorded in pieces, not lost:

- [Original ground pipeline](ground_render.md), `tools/render_ground.py` and
  `tools/finish_frames.py`: camera, world sampling, two-sample noise-mask
  anti-tiling, source PBR channels, finishing and macro layout.
- [Flat-ground review](research/custom_grass_sparse_r7.md): human source
  meshes, flat planes, approved spacing and native/high-resolution reviews.
- [Dry grass gradient](research/grass_gradient_r7.md): clean soil render,
  source palettes, source hashes and vegetation export.

The native-asset recolours used for Thin/Thick Scrub are a separate route from
the supplied PBR soil. Do not cite those recolours as proof of a PBR recipe.
Earlier flat Earth deliberately disconnected normals while adding visible
grass geometry. Do not blindly reuse that decision for a bare-dirt material.

R1 replaced the earlier anti-tiling with one photograph per one-metre tile.
R2 removed broad source-albedo variation, averaged three overlapping samples
and reduced normal strength to 0.3. This reduced the visible repeat but also
flattened useful source detail. Its 4x nearest-neighbour screenshot enlarged
already-small game pixels; it was not a close-up of the source PBR render.
Those changes were not justified by the author's approval or a comparison
against the earlier workflow. Preserve them as rejected probes.

## Material-first review

1. Resolve the **current** target group from runtime routing and the install
   receipt. Record what is actually installed. Do not label an already
   installed candidate as proposed, or confuse Driven Sand with Rocky Earth.
2. Verify the downloaded material's licence and source. Record source hashes
   and credits before use. Keep the archive, blend and texture files unchanged.
3. Append or resolve the supplied PBR maps. Inspect image names, dimensions,
   colour-space flags and node connections. Base colour is colour data;
   roughness and normal maps must retain their appropriate data colour space.
   Do not rebuild a photographic albedo as speckle noise or a mostly flat tint.
4. Render a **single source-sampling baseline first**. Keep diffuse, roughness
   and normal maps together. Preserve normal-map detail before testing whether
   reducing it helps. Use a flat quad, no displacement, no dome, no raised
   shingles. Texture normals do not move vertices.
5. Keep the established terrain view: orthographic 30-degree elevation,
   45-degree orientation, 2:1 projection, one game tile represented by one
   metre, native ground diamond 64x32. Larger material periods enlarge
   photographic features relative to the game tile; they do not change camera
   or geometry. The source's physical scale is a starting point, not assurance
   that its smallest features survive the game's pixel budget.
6. Test mapping scale before any texture processing. For Dirt, R3 tests 2,4,6 m
   while holding camera, lighting and source maps fixed. Sun-soaked profile:
   sun 1.8, Euler X40/Z-72; world strength 1.65, linear RGB 0.78/0.75/0.68;
   Standard view. The reviewed angle stays fixed. Native mean and grain can
   still need adjustment after material review; do not assume this lighting is
   approved for every source.
7. Show two distinct proofs: actual high-resolution **Cycles render pixels**
   for material inspection, and a single whole-patch downsample at native
   scale for game readability. Label them. A nearest-neighbour enlarged
   native image can diagnose pixel joins, but cannot prove 4K material quality.
8. Inspect both before sending them. If the source render is detailed but the
   native proof is muddy, first adjust feature scale and native finishing.
   Do not remove most colour structure just to obtain a low seam score.

## Anti-tiling comes after material readability

The original renderer samples the same source twice at equal scales, with
the second rotated 37 degrees and offset 0.31/0.57. A world-space noise mask
(scale 0.9/material period, detail 2; remap 0.42–0.58) selects between them.
It does not force every sample to contribute everywhere. R3 includes that
comparison, without the later high-pass albedo or third-sample averaging.

If rotating texture coordinates, transform normal vectors into the same
world basis before blending. The earlier raw normal-map blend should not be
treated as correct lighting evidence without checking this. Use identical
sampling and blend weights for corresponding PBR channels.

Evaluate the blend against the direct source baseline. Reject it if it
destroys readable soil structure. Do not hide the source colour under a flat
per-tile average. A common finer-grained border already failed in R2 by
drawing a diamond grid; do not repeat it.

## Native tile packaging and finishing

After author review of material scale and appearance:

1. Render whole continuous patches with overscan rather than independently
   filtering opaque soil against transparent black at every tile edge.
2. Earth group GM55, IDs305–456:36 singles; four 2x2 patterns; four 3x3;
   four 4x4. Piece order is `(row+column,row)`. Verify the actual runtime
   orientation before calling this in-game correct.
3. Downsample each continuous patch **once**, then cut pieces. Flat native
   pieces are64x32; their geometric diamond must be fully opaque. No dark
   holes, edge fringes, raised geometry or cropped overhang. Use metadata for
   the actual new rect/pivot; do not silently retain raised-sprite anchors.
4. The original finisher uses a mild alpha-normalized unsharp mask (sigma0.9,
   gain0.6), shade multipliers and a brightness calibration. These belong to
   its original input/layout. Do not apply them indiscriminately to a new
   bare-ground restart: first compare native exports with and without each
   finish, preserve source structure, and avoid sharpening specks into noise.
5. Reassemble complete patches and require exact RGB agreement with their
   cropped source. Then assemble **independent shuffled singles, mixed sizes,
   repeated macro patterns and four map facings**. A continuous plane proof
   alone cannot expose mismatched game neighbours.
6. Compare large-area appearance, seams, one-tile periodicity, colour spread
   and readable grain. Technical checks complement author review; no low
   correlation, complete alpha mask or successful load means artistic success.
7. Review neighbouring terrain families and transitions separately. Do not
   fix seams by erasing texture detail. Match overall colour/contrast and
   boundary sampling while preserving approved neighbouring art.

Only then freeze inputs, export and install from a scoped commit with the
game closed, receipt and rollback. User performs in-game acceptance. Follow
the shared CONVENTIONS.md; a preview is PROPOSED, never INSTALLED/ACCEPTED.

## Current executable recovery proof

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_dirt_pbr_r3.py -- --type earth --samples 64
python tools/preview_dirt_pbr_r3.py
```

Inputs: credited `assets_src/dirt_4k/` and original `tools/render_ground.py`.
Output: ignored `work/dirt_pbr_r3/`, with input hashes, source-node inventory,
four real source-map renders, native proofs and labelled comparisons. Copies
are in Downloads under `Byzantine Dirt PBR Recovery R3`.

This script is a material/scale review, not a complete tile exporter. 4m and6m
show more source structure than R2 locally; neither has author approval or
random-native-neighbour checks yet. Do not install these images as tiles.

## Native readability diagnosis — 2026-10-06

Author reports soft/thin texture relative to vanilla. Read
[terrain_readability_r1](research/terrain_readability_r1.md) before exporting
Rocky R2. Five extracted-stock/native crop comparisons show3.6–5.1x stronger
fine contrast in stock after brightness normalization, plus wider soil value
ranges. Fine blades mix heavily with soil in native pixels. R2 has pre-reduction
sharpening, not the old final-resolution unsharp step. Denoising is disabled;
do not claim it caused this. Moderate/strong local finishing-only probes are
review examples, not an approved recipe. Next proposals separate readable soil
feature scale, lighting/shadow separation and edge-limited native finishing.
Preserve current sources; no stronger Sun energy or per-tile sharpening by
assumption. Finish a continuous overscanned patch once, then cut; inspect native
halos/clipping and mixed-neighbour seams. L-16 remains open, no installation.


## Complete ground-only candidate exporter — 2026-10-06

After the author's R3 basic-ground preview approval, use
[ground_tiles_r1](research/ground_tiles_r1.md) for the first full native-frame
candidate. `build_ground_tiles_r1.py`, `check_ground_tiles_r1.py` and
`package_ground_tiles_r1.py` use frozen approved native fields, conservative
bank edit masks and native height silhouettes. The new partial theme is
PROPOSED; the old installed package is unchanged. The method/checks and remaining
runtime support are documented there. Do not confuse an export/payload PASS
with bank segmentation ground truth, author approval or a completed installation.
