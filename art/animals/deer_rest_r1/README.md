# Deer and stag folded-leg rest review — 2026-10-09

Author direction: “Good! Next let's see the deer and stag lie down.” The preceding
“Good!” approves the shown wolf R16 upright head/neck rest candidate only. It is
not acceptance of all animal animation, export or live integration. L-28 stays open.

Current separate candidates are work/deer_rest_r4/deer_rest_r4.blend and
work/stag_rest_r4/stag_rest_r4.blend. Proposed 3D previews, not installed sprites.
The deer and stag share original WildMesh skin but have separately protected
Quaternius source motions; the stag keeps the existing rack/contact death repair.

## Source and scope

* WildMesh 3D, [DEER demo](https://sketchfab.com/3d-models/3997d669818c4e0d8c8bcafb0a1ae2ee),
  CC BY-NC4.0. Original body, maps, rig, weights, antlers and actual two native
  demo clips retained. Credit and noncommercial restriction remain. No new intake.
* Quaternius, [Ultimate Animated Animal Pack](https://quaternius.com/packs/ultimateanimatedanimals.html),
  CC0. Each actual downloaded Deer/Stag FBX contains 13 clips, **no sit/lie clip**.
  Website totals do not establish local clip coverage. Protected full Idle supplies
  the resting breathing motion; procedural target adaptation supplies the folding
  and settling. This is not a human-authored cervid lie-down clip.
* Exact files/licence evidence: ../downloads_r2/source_receipts.json,
  ../../../docs/assets/landscape_assets.json and ../../../CREDITS.md.
* Original helpers directed by the project author, Astra (ChatGPT Codex).
  Public licence undecided. No Bear motion or new photo/model/texture imported.
  The [Commons deer reference](https://commons.wikimedia.org/wiki/File:Sitting_Deer.jpg)
  was located as a behavioural reference; its pixels were not imported or reused.
  The search-result camelid report is not a cervid motion reference and is not used.

## Protected inputs and actual anatomy

| Input | SHA-256 |
|---|---|
| work/deer_demo_fit_r1/deer_fit_r1.blend | 9d64c364b3ed46349d4293be2ead59af7f67db78b40a5455a549db60fdfc7787 |
| work/stag_corpse_r2/stag_corpse_r2.blend | a1e97d07f3a2cadad06f97a4649f2f7d3ff3dd777349262d64f29b2a28b0df28 |

Read-only inspector records actual 119-bone rigs, 6616-vertex body, four leg
chains and source actions. Fore chain LegF[L/R]1/2/3/Ankle corresponds to upper
limb, forearm, metacarpus and hoof; rear LegB[L/R]1/2/3/Ankle to thigh, tibia,
metatarsus and hoof. Their local axes are obtained from saved matrices, not
assumed humanoid bone rolls. Original ankle/toe descendants are not remodelled.

Four native-length three-link IK chains track measured hoof targets seeded with
folded carpal/hock directions. No stretching, mesh/weight edit or rest-bone edit.
The body lowers and pitches as a whole while the legs fold; neck/head retain an
upright resting silhouette. R3 delays ankle rolling until the second half of the
descent, retaining low planted hooves earlier. Rise reverses the complete descent.
Three 101-frame actions at 30fps; complete rest source loop, including its endpoint.
Native LieDown/LyingIdle/Rise and paired GROUND actions are added separately.
Existing Idle, walking, galloping, eating, attacks and corrected stag Death remain.

## Acceptance and retained failures

| Requirement | Evidence / gate | State |
|---|---|---|
| Deer and stag folded resting legs, upright neck | Actual material previews at four pilot cameras; full two-angle sequences | Author review pending |
| Complete lie-down, subtle rest and rise | Every 30fps frame, exact whole-body joins, complete cycle GIF | Proposed |
| Existing source assets/motion remain | Exact geometry/UV/weights/rest/material/attachment signatures; 55/57 original action curve signatures | Required saved audit |
| Body, hooves and antlers above floor | 1203 quarter-frame samples per animal including actual visible rack | Required saved audit |
| No scale deformation or sudden key flips | Original lengths, unit scale threshold .001, hemisphere-continuous quaternions | Required saved audit |
| Pose quality | All-phase multiangle visual inspection; author decides | Numerical checks cannot certify anatomy |
| No game change | No sprite/atlas/export/plugin/install/game/desktop operation | Preserved |

R1 fails: belly reaches -61mm and transitions -65mm; retain source, audit and
pilot. R2 raises the settled body by70mm and corrects complete breathing-loop
timing, but its first preservation audit erroneously compared animated antler
matrix_local against a different head pose. The proper invariant is authored
matrix_basis plus matrix_parent_inverse, parent type/name/bone and original mesh.
R1/R2 audit recipes and failure logs are frozen; no retrospective passing labels.

R3 retains planted early hooves but quarter-frame audit still finds -38.2mm
transition penetration. Full rest is already above ground. R4 changes **only the
contact-root actions**, stores original ground actions under BEFORE_R4_GROUND_,
and adds at most40.3mm lift where actual body/rack surfaces otherwise penetrate.
Hard stop above50mm; no raised tolerance for the old floor regression. R4 must
pass the same saved quarter-frame gate before being proposed for author review.

Localized hip skin edges reach approximately9x their original length in the
folded pose, although the 95th percentile stays below1.3. These old mixed hip
weights are not edited. Retain maximum-edge evidence; p95 is not full skin or
self-collision certification. Inspect the haunch/groin silhouette before export.
No clinical joint range claim. No native game integration acceptance implied.

## Reproduce and review

Use headless Blender5.2, two threads and exact local registered source assets.
Run these frozen recipes in order, preserving failed output folders:

1. tools/inspect_deer_rest_r1.py — inventory protected scenes.
2. tools/deer_rest_build_r3.py — full source-backed rest candidates.
3. tools/deer_rest_audit_r3.py — reproduces the transitional floor failure.
4. tools/deer_rest_contact_r4.py — separate root-only correction.
5. tools/deer_rest_audit_r4.py — reopen exact R4 scenes; source/floor/scale/joins.
6. tools/render_animal_reviews_r2.py -- --animal deer (or stag) --scene
   work/deer_rest_r4/deer_rest_r4.blend (or stag) --clips LieDown LyingIdle Rise.
7. tools/preview_animal_reviews_r3.py <render directory> — full frame boards,
   phases and standalone GIFs. tools/deer_rest_preview_r4.py — complete
   down/rest/rise cycles without resetting to standing at the end of descent.

For a four-camera pilot, copy the exact native scene bytes to a separate
<animal>_rest_r4_pilot.blend name and add --pilot. Pilot and full outputs otherwise
reuse numbered PNG names; never run both into the same render namespace.
Run the same preview packager with --pilot only on a pilot directory.
The existing material renderer uses original texture maps, fixed 30-degree
orthographic camera, identical .77 review-only scale, Cycles12 and source30fps.
No generated/painted sprite masks or pixel edits. GIFs use actual rendered PNGs,
source frame labels, 30/30/40ms timing, verified frame counts and complete motion.

Tracked REVIEW_RECEIPT.json records exact sources, frozen helpers, native/output
hashes, checks and limitations. Raw sample manifests/failure logs remain in ignored
work directories. Verified native backups and review files are in Downloads /
Byzantine Animal Review R2 / deer_rest_r4 and stag_rest_r4. Animals' native
phase/alt/offspring/shadow routing and live mixed-landscape/hunting QA remain next.

## Observed R4 checks

Both saved scenes pass:112 preserved original actions,2406 quarter-frame samples,
visible floor minimum about2mm, unit bone scales, p95 skin-edge stretch below1.3
and all4 whole-body joins exactly0.0m per animal. Full1212 rendered frames plus
120 four-camera pilot frames; each complete review GIF is301 frames/10.03s.
Native private-copy byte hashes verified. Hip maximum stretch remains explicitly
unresolved; source weights unchanged. Author verdict pending, not installed.

## Committed-byte failure and correction

Post-commit check of150f02a55a refused four recipes: Python write_text had
produced CRLF before execution, while rowcommit normalized the Git blobs to LF.
The actual working sources, registered hashes, native scenes and render inputs
were unchanged. Failure log is preserved in work/deer_rest_r4/
commit_check_150f02a55a_failed.log. Do not call that commit reproducible.
Keep the exact executed bytes of those4 frozen historical helpers with explicit
-text attributes; restore them in a separate correction commit and rerun the
unchanged committed-byte gate. Other recipes remain LF. Future derived recipes
must be written with write_bytes and checked for CRLF before first execution.
No rendered pixels, source signatures or numerical thresholds change.
