# Native action review framing incidents — 2026-10-09

L-28-ANIM stays OPEN. This is a single-agent self-audit of offline previews;
there is no installed failure or live acceptance claim.

## Contract

Use complete pre-made clips, preserve approved bodies/rests and every original
source action, show the whole motion at source speed from multiple views. Never
crop a failed clip silently, change the model scale to fit the review camera,
relax the .005–.995 projection guard or .0018m visible-floor guard, or present
a one-second fragment as a completed action. No game, desktop or sprite export.

## Observed failures and bounded corrections

1. **R2 bear walk, source frame45, view45:** fixed camera failed projection.
   Its source pelvis travels about1.55m horizontally by that frame. This is
   source world travel, not a broken walking pose. The partial render and
   `bear_locomotion.log` remain under the private round work directory.
   R3 follows horizontal native pelvis travel for Walk/Run only; all actual
   world curves and source meshes remain unchanged. This is a review camera,
   not an implemented production root-motion policy.
2. **First camera regression itself:** the diagnostic did not update the
   dependency graph after assigning a new camera location. Its projection
   used a stale camera matrix and falsely failed the candidate. Exact failed
   recipe `animal_native_actions_r2_camera_regression.py` and
   `camera_red_green.log` are retained. Audit of the full renderer found R3's
   pre-render projection had the same ordering defect on moving cameras.
   Actual rendering reevaluates the camera, but that did not make the prior
   guard sound. R4 explicitly updates the camera before projection.
3. **R3 bear attack-high, source frame33, view45:** the complete native rearing
   and traveling action exceeds ordinary standing/walking framing. Preserve
   `bear_secondary_r3.log` and its partial bank; it has no completion manifest.
   R5 measures the full action envelope in four directions, then changes only
   a uniform per-action review-camera zoom. Source motion and vertices do not
   change. It keeps R4's evaluation order and the original rejection thresholds.

## Reproducer / corrected checks

`animal_native_actions_r3_camera_regression.py` extracts actual camera assignment
expressions from the frozen R2/R4 renderer AST, rather than testing a rewritten
formula. With a freshly evaluated camera, original Walk45 framing is RED at
45/225 degrees (x=.0027245/.997275); corrected framing is GREEN in all four
witness directions. Its JSON still names the corrected slot `candidate_r3`;
the actual input script/hash is R4. This naming is historical, not another R3 pass.

R5 records original full-action framing success/failure and its measured fitted
scale per clip. The reopened R5 audit evaluates **every displayed frame/view**
from the exact saved scene at that recorded framing; it also rechecks original
mesh/UV/weights/rest-bone and all original action fingerprints. R2 boar and
R3 static-camera reviews get the same freshly evaluated replay check. Final
counts/hashes and actual pass/fail results belong in REVIEW_RECEIPT.json, not here.

## Remaining gates

Preview-camera projection/floor and unchanged source hashes do not prove
anatomical quality, every fractional contact, loop fidelity, native states or
production eight-facings framing. The source's old12cm penetration-bound failures
remain failures, independently of corrected visible floor. Donor retargets need
their own complete visual/contact review. No issue closes on these diagnostics.

Each failure's private recipe/log/partial output is retained and hashed by the
round receipt. Older recipes are frozen; successors carry the narrow corrections.
