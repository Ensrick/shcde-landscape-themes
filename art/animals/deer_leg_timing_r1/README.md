# Deer foreleg snap — L-28-LEG, 2026-10-10

**OPEN.** Parent L-28-ANIM and main C-LAND-03 remain open. This is a
single-agent investigation and self-review, not an independent certification.

Author report: “In all animations, when the front leg of the deer bends, it pops
back to the ground rapidly, too rapidly relative to the rest of the animation.
Idle, and walk, leg movements are bad”. The reported failure is in the offline
Animal Review App. No installed-game failure or approval is inferred from it.

## Contract and scope

| Requirement | Gate / current scope |
|---|---|
| No abrupt foreleg bend/return in idle or walk | Complete original/candidate loops, both 45/225-degree cameras; author motion verdict pending |
| Preserve body motion and cadence | Copy original full-body actions; change only both foreleg 1/2/3/Ankle rotation curves; retain 101/36 frames at 30fps |
| Preserve anatomy and assets | Original vertices, UVs, weights, rest skeleton and all 55 existing action curve signatures unchanged |
| Real contact and interpolation | Reopen saved scene; eighth-frame joint samples, quarter-frame actual skinned floor/stretch checks; compare failed baseline first |
| No rushed hoof rotation | Retarget source hoof rotation separately from parent-chain IK; reduce cartoon rotation amplitude to 30% for realistic hooves |
| Preserve approved rests and current review | Original rest scenes/GIFs and Animal Review App hash check; never overwrite them |
| All other affected actions | Still OPEN: other standing idles, grazing, gallop, falls, stag and fawn require the same source/saved-skin/complete-view review individually |
| Integration | No production atlases, runtime changes, installer, game launch or desktop action in this correction |

This first correction isolates **adult deer Idle and Walk**. A passing numerical
candidate does not close the author's broader “all animations” report. Existing
deer/stag rest approval stays scoped to the shown R4 down/rest/rise; it is not
revoked or expanded by this report.

## Frozen evidence and findings

Failed donor transfer: `work/deer_demo_fit_r1/deer_fit_r1.blend`, SHA-256
`9d64c364b3ed46349d4293be2ead59af7f67db78b40a5455a549db60fdfc7787`.
Current app's videos are copied unchanged from the earlier R2 material review.
Read-only inspection also covers the separately transferred stag scene. Exact
input/output identities and collection results are in `VERIFICATION.json`.

* **Observed, high confidence:** no negative quaternion sign steps in the seven
  sampled transfer clips for either deer or stag. Simply correcting q/-q signs
  is not a solution to this report.
* **Reproduced, high confidence:** the original three-link foreleg IK has no
  calibrated pole/continuous bend branch. Idle frames 80–81 and 84–85 select
  markedly different joint arrangements although the donor hoof path is smooth.
  One local metacarpal rotation changes about 157 degrees over a frame. Between
  integer keys, ankle height dips and rebounds while the donor keeps rising.
  Baseline quarter-frame downward ankle speed reaches 5.526 m/s in Idle and
  6.826 m/s in Walk; these are motion measurements, not a clinical standard.
* **Reproduced:** floor lift compensates for those interpolated foreleg dips and
  moves the otherwise planted opposite hoof as well. Floor correctness alone
  previously hid the motion failure.
* **Retained R1 failure:** a consistent bend branch fixes endpoint travel but
  preserving the old world hoof orientation also preserves a rapid hoof turn.
* **Retained R2 limitation:** direct donor hoof rotation fixes Idle, but the
  stylized donor still has exaggerated Walk paw rotation. R3 reduces that
  rotation amplitude while keeping its source timing; author judgement remains
  necessary. This is an art adaptation, not a universal animal joint limit.
* **Remaining skin risk:** original Walk's largest edge stretch is about 7.65x.
  The saved audit records its exact vertices/weights and the maximum foreleg
  stretch separately. An unchanged localized defect is not certified away by
  a better 95th percentile. Inspect hindquarter/groin skin in later gait work.

The earliest demonstrated failure is the original retarget/IK/bake, upstream
of GIF/MP4 encoding and the web player. Existing checks enforced floor, scale
and overall stretch but did not enforce joint-branch or landing continuity.
No runtime/native-state conclusion follows from these isolated sources.

## Correction method

Start from the original complete donor clip and protected target rig. Measure
the target upper limb, radius and metacarpus lengths in world space. Map the
donor's hoof target with the original 0.4248428786 motion scale. Keep the source
body, shoulder, hindlegs, head and tail motion.

Use the donor lower-leg rotation as the metacarpal direction guide. Project it
onto the nearest reachable cone if needed, without lengthening a bone. Solve
the remaining two native-length links analytically, keeping the elbow on the
caudal side of the shoulder-to-carpus plane. Use the measured rest orientation
to retain bone roll. Bake quarter-frame quaternion rotations with hemisphere
continuity; preserve other channels. Fit the paired floor controller against
the actual skinned mesh, then check the saved result between keys at eighth
frames. This sagittal-plane choice is a deer candidate, not a generic IK recipe
for arbitrary creatures or fallen poses.

The hoof orientation comes from the donor FF bone relative to its own rest
matrix, mapped to the target's rest matrix. R3 slerps that donor delta from
identity at 0.30 amplitude. Its toe descendants, geometry and weights remain
unchanged. No rendered pixels are painted to hide a bad pose.

## Reproduce

Use headless Blender 5.2, `--threads 2 --python-exit-code 3`. Frozen helpers are
registered with exact LF byte hashes in `docs/assets/landscape_assets.json`
before execution. Do not edit an executed helper; create a successor. Output
directories are deliberately single-use so failed candidates stay available.

1. `tools/deer_leg_timing_r1_inspect.py`: donor/target trajectories and sign
   checks, seven original actions for deer and stag.
2. `tools/deer_leg_timing_r1_joints.py`: measured joints around the failing
   original Idle/Walk frames.
3. `tools/deer_leg_timing_r1_build_v3.py`: current isolated R3 candidate at
   `work/deer_leg_timing_r1/candidate_v3/deer_foreleg_stable_r3.blend`.
4. `tools/deer_leg_timing_r1_audit_v5.py`: reopen failed baseline and current
   candidate; preserve all skin/joint measurements in `saved_audit_v5.json`.
5. `tools/deer_leg_timing_r1_render_v3.py`: every Idle/Walk frame at both fixed
   cameras; same materials, lighting and size as the original material review.
6. `tools/deer_leg_timing_r1_package_v4.py`: synchronized four-panel comparison
   in `Downloads/Byzantine Deer Foreleg Review R3`. Full 30fps videos, frame
   stepping, half/quarter-speed playback and hash-bound draft feedback. Existing
   R2 review/app remain untouched. imageio-ffmpeg is a local encoder dependency
   under `work/animal_completion_r1_tooling`, not a redistributed art asset.
7. `tools/deer_leg_timing_r1_verify.py`: baseline RED/current numerical gate,
   frozen inputs, approved rests and old app checks, review receipt.

Protected saved inputs must be recovered from the project's checkpoints; they
are not silently replaced by freshly generated .blend bytes. Imported FBX/maps
must match the registered sources before regenerating a source scene.

Retained helper failures: initial packager lacked its locally installed encoder
path; successor fixes dependency discovery. Audit v1 used unsigned quaternion
angle and mislabeled equivalent representations as near-360-degree rotations;
v3+ reports the shortest physical arc. Audit v2 stopped because its replacement
failed to select a fresh output name; v3 retains the original receipt instead.
These stopped or superseded runs are not acceptance evidence.

## Sources and licences

WildMesh 3D [DEER demo](https://sketchfab.com/3d-models/3997d669818c4e0d8c8bcafb0a1ae2ee),
CC BY-NC 4.0: original realistic body, maps, rig, weights and antlers. Quaternius
[Ultimate Animated Animal Pack](https://quaternius.com/packs/ultimateanimatedanimals.html),
CC0: existing full-body Deer/Stag motion. Exact licence evidence/file hashes are
in `../downloads_r2/source_receipts.json` and the landscape registry/CREDITS.
No new downloaded asset. Original correction scripts by Astra (ChatGPT Codex),
directed by the author; public project-art/recipe licence remains UNDECIDED.
Comparison is local personal preview; no public redistribution permission is
created by this work.

## Review and closure

Inspect the complete loops, especially Idle frames 79–88 and Walk 12–17, at
normal speed before slow motion. Check both front legs, hoof roll, knee shape,
contact and loop join. Numerical caps are regression tripwires, not proof of a
natural animal gait. The author must approve the corrected motion. Then carry
the correction through other affected clips and derivative animals separately,
retaining approved rest/death material and rechecking attachments/floor/shadow
and native state mapping. L-28-LEG is not closed by this first candidate.
