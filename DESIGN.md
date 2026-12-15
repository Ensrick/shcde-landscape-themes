# Landscape themes for Stronghold Crusader: Definitive Edition - design

Only decisions the author has confirmed go in this file. Suggestions stay in conversation until the
author picks them.

## Goal

- **A landscape theme switch** (author, 2026-09-26): in the Map Editor, one button flips a map from
  the stock Desert look to another theme. Same landscape, same map data, same game logic: the change
  is cosmetic only. Works on custom maps and on existing maps. Meant to be a reusable framework for
  more themes later.
- **First theme: eastern Byzantine / north Mediterranean** (author, 2026-09-26/27): less desert,
  still dry. Regions of eastern Byzantium and places where the Arab conflicts of 1181-1308 were
  still relevant, for example Cyprus and Malta.

## Rules

- **Mechanics are preserved 1:1** (author, 2026-09-27): every desert ground type gets one themed
  counterpart that keeps its exact role. Fertile ground stays fertile: the counterparts of oasis
  grass and thick scrub must remain the farm-suitable ground.
- **Full new ground tileset** (author, 2026-09-27): the stock scrub, grass and rocks are all
  desert-themed, so every ground type needs new art, not a remap to other stock tiles.
  **Updated direction, 2026-10-03:** the author requested investigating the retained
  SH1 DE dry grass and rough high-terrain art as alternatives to current dry grass
  and desert sand. Offline comparisons are ready; selected replacements are listed below.
  This supersedes the earlier exclusion of stock-to-stock remaps for these candidates.
  Follow-up: rough/rocky appearance approved; the first grass preview was identified
  as dirt grass and is not the requested separate grass. The author subsequently
  selected pale straw grass for thin scrub, golden grass for thick scrub, and full
  green grass for fertile Oasis ground. See `docs/research/retained_high_terrain.md`.
- **Trees and objects are 3D models** rendered to the game's sprite frames (author, 2026-09-27).
- **Creatures:** one themed variant per existing creature, as needed, functionally the same as the
  original (author, 2026-09-26).
- **No Firefly art is redistributed, modified or not.** Firefly refused permission (support ticket
  #47882, 2026-09-24). Stock art may be used as reference for scale, frame counts and layout.
  Native and SH1 DE frames, including recoloured derivatives, are local-only
  comparison/installation material and must not be included in distributable
  theme payloads; see `CREDITS.md`.

## Replacements

### Flora

| Stock | Byzantine theme | Status |
|---|---|---|
| Olive tree | Native tree with approved darker LUT | Installed 0.2.3, 2026-10-03 |
| Date palm | Keep stock | Confirmed 2026-09-27 |
| Shrubs | Keep stock | Confirmed 2026-09-27 |
| Coconut palm | Aleppo pine | Confirmed 2026-09-27 |
| Slender palm (tree type 4, "Cherry" in the SE headers) | Mediterranean cypress | Confirmed 2026-09-27 |
| Fruit bush (apple / "Big Bush", flower and fruit stages) | Pomegranate | Confirmed 2026-09-27 |
| Cacti | Spiny broom or juniper (author to pick) | Confirmed 2026-09-27 |

Rule behind the table (author, 2026-09-27): every tree that is not an olive or date palm gets a
regional replacement.

### Ground

Every desert ground type, including its transition/edge frames, gets a themed counterpart. The full
list is in `docs/research/tile_inventory.md`; each counterpart is added here once the author
picks it.

| Stock | Byzantine theme | Source texture | Status |
|---|---|---|---|
| Earth | Withered grass, with a dry recolour of the medium grass scattered on it | `withered_grass_4k.blend` + `grass_medium_*` recoloured | Confirmed 2026-09-27 |
| Earth and Stones | The Earth dry grass with stones on top | `withered_grass_4k.blend` + `stone_small_a/b/c` (models_blend.zip, textures.zip) | Confirmed 2026-09-27 |
| Scrub (light/thin scrub) | Pale straw-colored grass | SH1 DE `tile_land_macros` 761–912 -> SHCDE 761–912 | Installed 0.2.3; supersedes grassy path |
| Thick Scrub | Golden grass | SH1 DE `tile_land_macros` 609–760 -> SHCDE 1193–1344 | Installed 0.2.3; supersedes custom leafy grass |
| Driven Sand | Rough / rocky earth | Retained SHCDE `tile_land_macros` 1497–1648 -> 609–760 | Installed 0.2.3 |
| Oasis Grass (the only farm-fertile ground) | Full green grass | SH1 DE `tile_land_macros` 305–456 -> SHCDE 457–608 | Installed 0.2.3; supersedes custom leafy grass |
| Rocks (bumpy, cover a full tile, `tile_rocks8`) | Grey SH1-style rocks and cliff faces | Native crag reuse, local SH1 imports, grey-treated Crusader-only large shapes; see `docs/research/selected_terrain_install.md` | Installed 0.2.3 |
| Stone deposits (quarry), iron | Keep stock | - | Confirmed 2026-09-27 |
| Gravel (the small stones, not Earth and Stones) | Keep stock | - | Confirmed 2026-09-27 |

Custom 3D ground textures above are author downloads; source and license to record
in `CREDITS.md`. Selected native terrain is a separate local-source path; no native
pixel files have been added to the distributable theme. The selected terrain and darker olives are now installed locally in 0.2.3;
see runtime/READINESS.md for current verification and visual QA.

**3D grass scattered on the ground textures** (author, 2026-09-27): grass models
(`grass_medium_01_4k.blend`, `grass_medium_02_4k.blend`) are spread over the ground surfaces.

### Creatures

Each stock creature that needs it gets a themed look on the same behaviour. Picks to come from the
author.

## Unified Mediterranean ground foundation — author, 2026-10-06

"My plan is to create a tile set all from one base ground texture."
"I need a good dirt texture that suits the Greek landscape. Then, we can
start overlaying basic groundcovers like rocks and grass on that for
different types of terrain."

Use one shared Mediterranean/Greek soil material underneath the terrain
families. Rocks, grass, scrub and other groundcovers form the visible variants;
exposed earth remains consistent so adjacent types fit together. Keep
Crusader's existing map logic and terrain eligibility: farms and other
buildings remain restricted to their existing allowed ground types. Elevation
must not select another ground palette or change the terrain type/fertility.
The retained SH1 DE terrain art is reference for this new unified tileset,
not a collection of independent final bases. Approve bare soil first, then
add groundcover layers. Houses remain paused until terrain is solved.

## Shared-soil grass coverage — author, 2026-10-06

"use our existing grass and just have it cover more or less"; "Sparse,
medium and thick for our scrub, thick scrub and oasis ground replacers all
using this dirt as a base." Preserve existing grass size and the approved
R5 sunny dirt (author: "Excellent"). Start the preview with bright warm
green, using the earlier medium grass as a colour reference. This supersedes
separate grass base textures for this new unified-soil candidate, not the
installed set. Exact palette and density counts await preview approval;
Crusader terrain/farm eligibility remains unchanged. Candidate details live
in docs/research/mediterranean_grass_r1.md and backlog L-13.

## Grass coverage correction — author, 2026-10-06

After the R1 preview, the author requested brighter, larger grass and
corrected the targets: Thin Scrub30–40%, Thick Scrub70–80%, Oasis nearly100%.
Earth stays almost bare, with "a bit of a blade or plant here and/or there".
The immediately preceding suggestion of Earth30–40% is explicitly withdrawn.
These targets replace the earlier R1 count experiment; the common approved
R5 dirt remains underneath every family. Candidate size, palette and exact
scatter counts still need visual review, tracked in L-13 and
`docs/research/mediterranean_grass_r2.md`.

## Grass target revision — author, 2026-10-06

"Make the oases90% Thick78% thin50%, and make the grass a little brighter
and warmer." Current coverage targets are now Thin Scrub50%, Thick Scrub78%,
Oasis90%, superseding the previous30–40/70–80/nearly100% direction. Earth
still has only occasional tiny plants. Plant size and approved R5 common
dirt remain as the existing preview. Exact palette and exported tile
appearance await review; see docs/research/mediterranean_grass_r4.md and L-13.

## Grass variation and coverage revision — author, 2026-10-06

"The colors look good, but it's too monotone"; "Some slightly darker and
some slightly lighter randomly scattered"; "coverage ... about30 60 90".
Thin Scrub30%, Thick Scrub60%, Oasis90% supersede50/78/90%. Retain the R4
base palette, existing plant size and approved shared R5 soil; Earth stays
almost bare. Add modest light/dark tones per 3D plant, not per terrain tile.
The suggested final sharpening is a separate comparison until chosen.
Coverage/variation/finishing appearance is still proposed, not installed or
accepted in game. Reproduction and evidence: docs/research/mediterranean_grass_r5.md;
backlog L-13.

## Lighter and dry grass clumps — author, 2026-10-06

"The lighter clumps will need to be less saturated"; "make some on the thick
and thin look dark/dead, and do the same for the oasis". Keep the30/60/90
coverage direction, shared soil and plant size. Desaturate the lighter green
clumps and add a small scattering of dark/dry plants to all three grass
families. The exact dry-plant proportion and appearance need preview review.
Record settings and evidence in docs/research/mediterranean_grass_r6.md, L-13.

## Grass scale feedback — author, 2026-10-06

After the dry-clump preview: "Too dark I think" and "Also, can you make the
grass blades smaller". Revise the preview brightness and blade size; retain
the existing30/60/90 grass coverage direction and shared approved soil.
Exact size reduction and appearance remain preview choices for review.
Settings and evidence: docs/research/mediterranean_grass_r7.md, L-13.

## Half-size grass with unchanged cover — author, 2026-10-06

"The individual grass bits are still too big, try reducing them to 50% their
current size while keeping the coverage the same". Scale the current R7 grass
plants to half-size; increase plant counts as needed to retain Thin/Thick/Oasis
coverage of about30/60/90. Preserve the colours and common soil. Review evidence
and reproduction: docs/research/mediterranean_grass_r8.md, backlog L-13.

## Thin/Thick grass grouping — author, 2026-10-06

"That's good, for the thin and thick ones, can you clump them a bit more so
it's less spread out too thin?" Retain the R8 smaller plants and colours,
and the30/60/90 coverage direction; group only Thin/Thick more loosely into
patches. Earth/Oasis stay as R8. Positive preview feedback does not imply
installed acceptance. Evidence/settings: docs/research/mediterranean_grass_r9.md,
backlog L-13.

## Intermediate grass grouping — author, 2026-10-06

"I want something between loose patches a and more spread". Soften the
Thin/Thick distribution between the R8 even spread and R9 patch layout;
preserve the smaller plant size, colours, common dirt and30/60/90 cover
direction. Earth/Oasis remain unchanged. Evidence/settings:
docs/research/mediterranean_grass_r10.md, backlog L-13.

## Smaller, more numerous grass clusters — author, 2026-10-06

"Ok, I was thinking more and smaller clumps rather than large and bigger."
Thin/Thick should have more numerous small groups rather than broad density
patches. Retain individual blade size, colours, common soil and30/60/90
cover direction. Earth/Oasis remain unchanged. Evidence/settings:
docs/research/mediterranean_grass_r11.md, backlog L-13.

## Common ground sunlight and original stones — 2026-10-06 (Astra)

Author approved R11 smaller clusters: "Great, I think we have it." Distribution
only; brighter lighting must apply to every ground type, not just grass. R13
uses one shared scene preset for Earth/Thin/Thick/Oasis, preserving their exact
plant transforms and 30/60/90% grass coverage. Rocky/future families must use
the same preset; they are not newly exported by this four-family preview.

Author requested sparse stones across grasses, then authorized original ones
when the old stone source/licence could not be verified. R13 uses five original
procedural limestone shapes/material, with registered authoring source and full
placement recipe. The old download remains UNVERIFIED and unused in this round.
Mandatory import records and checks: docs/ASSET_PROVENANCE.md. Inventory includes
all current ground source files; its scope does not certify unrelated assets.

R13 PROPOSED: brightness/stone review pending. No native export/install or new
in-game acceptance. Evidence and exact reproduction: docs/research/mediterranean_grass_r13.md.

## Rocky/Earth coverage direction — 2026-10-06 (Astra)

Author approved the shown R15 sunny grass-and-stone appearance with "Grand"
and requested "rocky terrain now, which is just 10% grass coverage more rocks,
maybe a few larger ones". Follow-up: "For the regular earth we should do 5%
grass coverage maybe". Current targets: Earth5%, Rocky10%, Thin30%, Thick60%,
Oasis90%, all sharing the same soil and R15 sunlight. Preserve approved grassy
previews. No native export/install or game acceptance implied by this direction.
Candidate recipes and verification are in docs/research/mediterranean_rocky_r1.md;
older almost-bare Earth notes are historical.

## Rocky/Earth density and all-family surfaces R2 — 2026-10-06 (Astra)

Author: "Perhaps 5% grass on rocky and 2% on regular", with "rocks more
haphazard, vary in size a bit more" and "unique texture" applied to all rocks
and grass, including shapes/shadows/texture. Follow-up: "For the earth and
rocky also make the some of the grass a bit darker green". Targets now
Earth2%, Rocky5%, Thin30%, Thick60%, Oasis90%. Retain common sunny soil/light;
revise 3D surfaces on all families, with darker living-green clumps on Earth
and Rocky only. These supersede the R1 density targets, not in-game acceptance.
Recipe: docs/research/mediterranean_rocky_r2.md. Houses remain paused.


## Terrain contrast and readability direction - 2026-10-06 (Astra)

Author: "our colors are a bit too bright actually for the dirt", "Try applying
both now", then "The stronger finish helps, but we need it to be even stronger,
and perhaps more plants and rock types". Apply stronger contrast and native
sharpening across the new ground set with slightly darker exposed dirt. Source
variety remains exploratory, not a settled density or species change. Review
recipe/evidence: docs/research/terrain_finish_r2.md; backlog L-16.


## Darker soil beneath preserved Thick finish - 2026-10-06 (Astra)

Author: "I think thick is good, the dirt texture under all of them is perhaps
too bright". Preserve the shown R2 Thick vegetation/contrast/sharpening while
darkening shared soil under all five families. This appearance feedback is not
native tile or in-game acceptance. Candidate: docs/research/terrain_soil_r3.md;
backlog L-16. Source variety remains a separate optional experiment.


## Basic ground R3 preview approved - 2026-10-06 (Astra)

Author: "Perfect! That covers basic ground, we have more to go though."
Preserve the basic-ground appearance at29c682c: darker shared soil beneath
Earth2%, Rocky5%, Thin30%, Thick60% and Oasis90%, with R2 sharpening/contrast.
Further terrain elements should reference this palette and finish. Approval
covers the shown preview, not native joins/transitions/export or game acceptance.
Evidence: docs/research/terrain_soil_r3.md; backlog L-16.


## Bright, lush landscape and forest/coast limits - 2026-10-06 (Astra)

Author: "this game is supposed to be a bit lush and bright". Preserve the
approved basic ground but make subsequent landscape choices reflect that
direction. Forests use the existing Thin/Thick/Oasis grass replacements where
trees can grow/spread; no separate woodland-floor terrain. Author: "The Coastal
ground is already fine"; preserve it. These supersede earlier general dry-theme
wording. Inventory/suggestions: docs/research/terrain_style_inventory_r1.md;
those appearance proposals are not confirmed replacement choices. Backlog L-17.


## Marsh, pitch, beach and elevation scope - 2026-10-06 (Astra)

Author: "marshland is pretty much going to stay the same, so is oil and so is
beach". Preserve these; comparing SH1 alternatives is exploratory and does not
select a replacement. Elevation surfaces must match our natural ground using
the approved earth texture, fitted to native sprite coverage/pivots without
gaps. Include non-central variants and actual bank/shore artwork in review;
central ground patches alone are insufficient. Reference findings and routing
limits: docs/research/ground_variants_r1.md; backlog L-17. The new elevation
replacement is not yet implemented, exported or installed.


## Complete ground-only assignment - 2026-10-06 (Astra)

Author: "fully completing terrain tiles (not objects, animals, trees, plants,
etc)" using what is available now. Use the approved shared terrain for all
required ground variants/elevation surfaces and replace only the appropriate
land portions in mixed edges. Preserve the portions and types not selected
for replacement, including marsh/pitch/beach/water. The unused alternative
macro terrain is established as retained inside Crusader; preserve these
source blocks. No new object/building/tree work belongs to this assignment.
Implementation/review status: docs/research/ground_tiles_r1.md, backlog L-17.


## Terrain in-game R1 feedback — 2026-10-07 (Astra)

Author endorses the shared-soil method: “Having our own earth and then building
on that works much better because the terrain all feels like it fits together”.
Preserve that method and all existing checkpoints. Installed0.2.7 remains the
review baseline, not an accepted final terrain package.

Next review: grass coverage Thin25%, Thick55%, Oasis80%; preserve Earth2% and
Rocky5%. Increase existing grass and ground-stone geometry25% relative to the
installed source, not back to the original large imported grass. Author:
“the ground is way too sandy and bleached ... back to a more earthy tone”.
Retain sharp contrast/detail; darken and neutralize exposed soil uniformly under
all families. New limestone is slightly too bright; retained Firefly rock art
is too dark and should resemble sandy-white limestone while retaining relief.
The author reports unchanged grassy marsh edges; show those separately and
preserve native wet soil/reeds. No install requested for this revision: preview
first. Reproducible candidate/evidence: docs/research/terrain_scale_r4.md; L-17.

## Mixed landscapes: palette selection, not map replacement — 2026-10-07 (Astra)

Author: “I decided I want all the palm trees to be placeable too” and “Instead
of changing the entire map template, just have a menu swapping option ... map
makers can make a blend of landscapes like greek coastline next to a desert”.
This supersedes the map-wide switch as the intended future editor workflow.
Use a landscape palette menu to choose the look of new terrain/object/building
placements, without changing existing placements. Preserve every existing native
and Byzantine version, including palms and both olive looks. Maps retain mixed
looks when saved/loaded and played; selection must not be merely an editor view.

Kermes oak is a queued tree candidate. Date palm can be its Byzantine counterpart
while native date palms remain available; the exact native tree mapping and
model adaptation require inspection. A binary “non-native” toggle was an initial
idea; the broader palette selector is preferred for multiple future landscapes.
Keep existing assets/install intact while developing that feature separately.
Implementation plan and gaps: docs/research/mixed_landscape_palettes_plan.md;
backlog L-18/L-19. This is a decision, not implemented or accepted runtime behaviour.


## Oak variants and authored wind — 2026-10-08 (Astra)

Author: “the oak trees look like clones. Did it not come with 3 variants?”
Then: “the animation it came with isn't useful. We should do our own to
match the ones we have”. Preserve all three source oak shapes and use our
existing forest wind method rather than donor standing animation. New shapes
need complete growth/fall/harvest/facing banks and stable per-tree selection;
changing the editor palette must never recolor already placed trees.
Preview one motion change at a time before release. L-26 tracks delivery.
## Greek wildlife sources — author2026-10-08

Use the Quaternius deer, stag and wolf models **and their animations** for Greek
landscape animal replacements. Author: "we should use the deer, stag, and wolf
models and animations"; "get started on the wiring up the wolf and deer as
replacements when set to byzantine landscape". This follows the standing
next-placement-only mixed-landscape rule. Do not import Stronghold1DE animal art.
Downloaded farm pig/boar conversion and other animal models are later work.
Candidate details and unresolved carrier/lifecycle decisions belong to L-28,
not confirmed design. Keep existing animals and earlier landscape work intact.
## Realistic wolf animation fitting -2026-10-08

Author: "I downloaded a demo wolf model. Can you maybe try fixing it to the animated quarternions one?" Completed archive identified by author as wolf-realistic-3d-model-demo-free(1).zip. Work is a separate source/motion proposal; preserved CC0 animals and installed landscape remain unchanged. No approval of donor source, native sprites or new gameplay is implied. See art/animals/wolf_demo_fit_r1/README.md; L-28 stays open.
## Animal animation scope -2026-10-08

Author: "Good, we only need animations to match what they have in-game".
Production animal art covers the actual native carrier states and facings only,
including its death/corpse alternatives. Source-library jumps, howl, extra
idles/hit reactions are optional unless used natively; a source inventory is
not a mandatory animation checklist. Native state routing must be verified.
## Resting wolf head and neck (author, 2026-10-09)

The side-lying wolf keeps its head facing in the direction of its paws.
“Have it's head upright a bit it's neck is on the ground right now, head is up,
both head and neck.” Both neck and head must be visibly raised, while the
resting torso and legs retain the existing pose. Prior numeric head-direction
checks do not establish this neck silhouette. Candidate/approval details stay
in art/animals/wolf_rest_r16/README.md and L-28; no new in-game approval implied.

## Author animal rest direction — 2026-10-09

Author approves shown wolf R16 upright head/neck rest with Good! and next asks to see deer/stag lie down. Separate folded-leg resting poses and complete lie/rest/rise reviews required; preserve models/source actions. Proposed R4 offline previews and native copies, art/animals/deer_rest_r1/README.md. No deployment request or full unit/game acceptance inferred.
## Wildlife animation scope2026-10-09

Author: start each animal and work through the checklist using as many pre-made animations as possible. No new corpse-removal animation/mechanic; retain grounded final corpses. No wolf juveniles are required by current wolf/hyena artwork. Gazelle fawns still require native age/sex coverage. All approved rests preserved;19 supplied bear/boar actions and1 full-body CC0 Pig Death donor are offline review candidates in art/animals/native_actions_r2. Do not rename boar wound to death/attack: viewed as standing hit reaction. Every missing action/native state/alternate/facing/shadow/live gate stays open; no install in this round.
## Wildlife death effects author direction2026-10-09

Arrow death reuses the same ordinary full-body death action with an embedded arrow; all five animal death routes get blood splatter. Preserve corpse hold and approved rests. Bear fur should be darker brown, via original material maps and unchanged lighting. Separate offline R1 review candidates and exact evidence: art/animals/death_effects_r1/README.md. No native export/install/live acceptance or issue closure implied.
## Wolf sitting review contract — 2026-10-09

L-28/L-28-ANIM: use whole artist-authored animal motion first; canine retargets require named hock/ankle/paw/toe hierarchy, unchanged original-length skin and all original source actions, separate support/deformation and full-motion continuity gates, complete multi-angle review before export. R7 full sit cycle is PROPOSED; approved R16 side-rest untouched. Frozen art/animals/wolf_sit_r1 evidence retains R1–R6 failures. No runtime or install in this art round.
## Wildlife species and carry contract — author2026-10-10

Deer/stag are cosmetic native gazelle variants and keep the native type44
hunting/meat/carry path; both return as the retained deer-on-shoulders artwork.
The author does not request another carry-art verification. Wolves and bears
use SH1DE stats AND behavior; hyenas may supply identical defaults only where
a direct comparison establishes equality. Current audited wolves differ in
health and melee, so a cosmetic-only hyena reskin is insufficient. Bears take
the lion slot with bear stats/behavior. Boars replace the camel GUI entry only
in the Byzantine palette, but are new animals, not camels; native carrier is
not chosen merely from the replaced GUI entry. Preserve native counterparts on
mixed maps. Exact decisions/data and pending integration: docs/research/animal_native_logic_r2/README.md.

## Hyenas weakened by this mod — author2026-10-11

Author: "Hyenas should be5000 and50, and we'll make wolves identical in that
regard as well"; "Part of our mod will be nerfing those hyenas to be weaker
than lions." Both hyenas and wolves get5000 maximum health and50 normal melee
as the Byzantine mod baseline; lions keep their existing strength. This
supersedes any proposal to keep native hyenas at12000/100 while nerfing only
Greek wolves. Preserve the independent Unit Stat Editor and explicit custom
configs. The remaining SH1 wolf/bear behavior requirements are unchanged.
Recorded preset runtime/presets/hyena_wolf_balance_r1; L-28-HYENA stays open
until runtime installation and verification.

## Separate Greek landscape consumer — confirmed2026-10-17

Author: “We are going to make the Byzantine landscape a separate plugin that uses a framework I am making for adding new terrains to the editor”; “Call it Greek, set it up for the new3.1 plugin.” Display name Greek; dependency is the current Landscape Framework0.3.1. Greek owns its content and consumes public framework services. The framework owns the generic editor menu, accepted placements, render routing and persistent landscape identities. Selection still changes future placements only; mixed landscapes remain required. Preserve existing source art and old byzantine save identities until explicit migration. This decision does not rename Byzantine units or imply framework world-provider support is already implemented. docs/GREEK_FRAMEWORK_031.md.
