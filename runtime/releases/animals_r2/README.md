# Animals 0.2.0 — private game review

Use the existing Landscape dropdown. Byzantine affects **future placements**;
changing the dropdown does not restyle existing animals. No new dropdown,
global map switch, base-game asset overwrite, troop changes or sound changes.

| Native editor button | Future Byzantine placement |
|---|---|
| Gazelle | Deer/stag, alternating an exhausting two-entry pool after random first pick; native fawns retained |
| Hyena | Grey wolf |
| Lion | Brown bear |
| Camel | Unchanged — boar adapter withheld |

The editor's animal button artwork/placement ghost remains native for this first
installation. The live placed bodies use the custom complete eight-facing banks.
Previously placed animals remain native; place fresh animals to review this build.

## Runtime

Separate `LandscapeAnimals` plugin requires installed LandscapeThemes0.4.2 and
SE2.14.1. Registers save metadata keyed by native global identity, not recycled
unit IDs or screen coordinates. Captures the native animal editor wrapper around
its entire original call; tags its synchronous create notifications. Map lifecycle
hooks clear records before loads and the SE mod-save handler restores persisted
per-animal appearances. Pack offspring can inherit a verified living tribe
leader's saved style, never the current dropdown. Native hunting remains intact:
both Greek deer variants retain type44, which selects the retained deer-carry bank.

Untouched hyena defaults become5000HP and half the native outgoing matrix
(50 ordinary melee); Greek wolves share this carrier. Explicit nondefault configs
retain priority. Native lions stay unchanged. Greek bear instances become20000HP,
delay1 and take15000 from ordinary arrows/bolts, with native100 ordinary melee.
Bear behavior still uses the lion state machine. Exact SH1 behavioral equivalence
is **unverified** and remains open; equal stats are not proof of equal AI.

Unknown draw keys, nonzero native chop, missing art or art-load failure retain
the original native draw. Alternative water images mask the native lower-body
cut at the same ground anchor. `Diagnostics/TraceFrames` logs at most4096 native
state/frame tuples per map; startup and terminal errors are logged distinctly.
Rendering sources are unchanged, including corrected deer legs and in-place bear
locomotion. Final sampling follows native phase counts, so native clocks are
preserved; movement/rest/death cadence must still be reviewed in-game.

Boar art is complete offline, but native predator AI has autonomous acquisition,
generic melee acquisition and retained pursuit paths. Installing an ordinary
wolf-painted boar would violate contact-only aggression. See
`tests/animals_r2/BOAR_ADAPTER_REVIEW.md`; no guessed native AI writes installed.

## Reproduce and install

Headless Blender5.2 only. `tools/animal_export_r2_plan.py` freezes approved scenes
and exact native bands; `animal_export_r2_native.py` reads local sprite metadata.
Render each species to `work/animal_export_r2/render_final_<species>` using
`animal_export_r2_render.py`. Renderer verifies original scene bytes and registered
source lineage. Camera30° above ground,8facings, fixed per-species calibration,
512px padded canvas,2× supersampling at original native pixel scale, Standard color, sun2.5, sky strength0.75, transparent body-only
render. `animal_export_r2_pack.py` downsamples to256px then crops to visible bounds plus ground anchor and packs deduplicated rectangles, modest final sharpening,
adds ground-anchored flattened silhouette shadows and verifies every native key,
alpha bounds and pivot. Failed noisy shadow-catcher output is preserved locally;
it is not installed. Do not reuse cached frames after changing a rendering recipe.

Commit the complete release, tests and installer. Run
`python tools/diagnostics/install_animals_r2.py --game <game directory> --install`.
This exports committed inputs, runs metadata/kernel checks, builds with warnings
as errors, verifies atlas hashes and official SE currency, then delegates to the
shared game-closed, install-lock, hash/backups/protected-inventory/whole-ABI
transaction. Source and install receipts remain in ignored work and the shared
ABI receipt directory. No game launch. Rollback command is in the install receipt.

## Author checks — issues remain open

Place native animals with Desert; switch to Byzantine and place Gazelle/Hyena/Lion.
Confirm earlier animals do not change. Review movement/rest/attacks/deaths,
all directions, shadows, fawns, visible arrows/blood, hunting and save/reload.
Compare hyenas/wolves versus native lions. Inspect bear movement and damage.
Installation and offline checks do not mean in-game acceptance.

## Attribution and rights

WildMesh3D: deer/stag/fawn derived from Deer Demo, CC BY-NC4.0;
wolf from Wolf Realistic Demo, CC BY-NC4.0; bear from Bear Animated, CC BY4.0.
Quaternius: animal animation sources, CC0. Exact model links, licence evidence,
source bytes and transformations are preserved in PROVENANCE.json. Original
retargeting/timing/shadow/export recipes by the Byzantine project (Astra/ChatGPT
Codex), directed by the author; public recipe licence undecided. Firefly native
metadata is inspected privately; extracted native pixels are not in these atlases.
This package is for private noncommercial author testing; public redistribution
has not been approved. The separately staged personal-use boar is not packaged.
