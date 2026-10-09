# Animal animation review R2 â€” 2026-10-08

PROPOSED. L-28 stays OPEN. Author asked to identify required native wolf states,
then attempt deer/stag. Bear and boar downloads are intake only. No source model
publication, atlas export, runtime change, install, game launch or desktop input.

## Current private review

Downloads/Byzantine Animal Review R2: wolf_native_r8/, deer_fit_r1/,
stag_corpse_r2/. Use these three current folders. Older wolf_native_r5/r7 and
stag_fit_r1 pilots are investigation evidence, not current proposals.
Each complete clip has a full timed two-view GIF (45/225 degrees) and phase
sheet. Four-direction pilots supplement key resting/death poses. Review scene
copies are byte-verified in scenes/; hashes in review_receipt.json.

| Animal | Current full preview actions | Remaining before native release |
|---|---|---|
| Wolf R8 | LieDown, LyingIdle, Rise, ArrowDeath, DeathComplete, Idle, Idle_2, Idle_2_HeadLow, Walk, Gallop, Attack | Author motion/appearance approval, paw sliding/reach and localized skin assessment, exact carrier/state/cadence/alt/shadow routing,8-facing export and live QA |
| Deer R1 | Idle, Idle_2, Idle_Headlow, Walk, Gallop, Eating, Death | Arrow death, rest/stand transitions, age/juvenile mapping, author review and production export/integration |
| Stag corpse R2 | Same seven, with rack contact corrected in full Death | Same gaps; anatomy/source strain and rack/neck motion still reviewable proposals |
| Bear | 81 actual FBX clips inventoried | Fit/render original known-problem rig, choose actual native states/carrier, author review |
| Boar | Intake receipt only; not imported | Resolve conflicting page/API terms before use, inventory actual FBX, then fit |

## Wolf change and failure trail

Protected R4 checkpoint SHA830348bbfa980b7fb0d287cc7ce5a444ff519d5c697c390db54439ecdf9ed7a5.
R5 and R6 failed rest floor clearance; preserve them. R5's first visual diagnosis
was disproved by evaluated vertex weights: front carpal LegFR3 penetrated floor.
R7 uses two long front elbow links plus a geometric carpal orientation; hind
chains retain three links. Complete source Idle underlies the low-body rest;
four paw targets couple the body. Rise reverses the complete descend trajectory.
Original geometry/weights/rest/source curves protected; not a certified new
biomechanical solver. See ../wolf_native_r5/FAILED_R5.md.

ArrowDeath:12frames original full-body right hit reaction,8-frame full-pose
join, complete source fall and30-frame corpse hold. Arrow is original small
3D geometry rigidly skinned to Chest in the frozen bind transform; early R5
posed-matrix conversion made it float and was rejected. Pool grows beneath
final Chest/Pelvis landmarks. DeathComplete uses the full fall plus same hold.
R8 adds original-length three-link tail settling; original pre-adjustment actions
are retained. Review scale/light is provisional, not a native atlas.

Playback requires paired actions: rig NATIVE_<clip> (new wolf states) or
QT_TRANSFER_<clip>, CONTACT_ROOT GROUND_<clip>, plus Chest_Arrow/Corpse_Pool
ARROW_<clip>/POOL_<clip> actions where present. Use render_animal_reviews_r2.py as the exact
switching recipe; disable unrelated prop visibility/actions when switching.
Selecting only a rig action can display the wrong contact/prop state.

## Reproduction and release gates

Restore exact registered source archives and private R4 checkpoint. R7 asserts
that checkpoint's exact hash; recreating a visually equivalent .blend with a
new byte hash is not the same protected input. The private scenes folder keeps
the checked input along with current outputs. Source intake/inspection helpers
and receipts preserve models and unmodified maps. Run wolf_native_states_r7.py
then finish_animal_corpses_r1.py -- --animal wolf. R5/R6 are retained failures,
not required steps. Deer/stag procedure is ../deer_demo_fit_r1/README.md.

Use headless Blender5.2 --background --disable-autoexec --python-exit-code1
-t2 --python <helper> -- <arguments>. audit_animal_fit_r3.py requires --animal,
--scene, --clips with exact NATIVE_/QT_TRANSFER_ action names. Renderer uses
short clip names. Render full timelines, not one-second snippets; then ordinary
Python preview_animal_reviews_r3.py <render-directory>. Review light: Cycles12
samples, no denoise, Standard, world0.75, sun2.5/10degrees, elevation30degrees,
512px orthographic; source30fps. Pixel-identical GPU reproduction unproven.

Native chart documents artwork, not simulation state IDs. No guessed modulo
routing. A renderer-only floor pass includes visible antlers/props at rendered
phases; body audit samples half-frames. Distinguish these scopes. Raw audit R2
native reference is INVALID (REST). R3 explicitly samples original native clips
in POSE. Source strain comparison does not excuse candidate distortions.

Before release: eight facings/all required native banks, actual cadence/pivots,
per-object future-placement identity and offspring, save/reload and mixed maps,
hunting/predator behavior, licence/attribution and author acceptance. No issues
closed on numeric passes alone. New frozen helper bytes are checked against
actual commit blobs by tools/check_animal_round_commit_r2.py.
