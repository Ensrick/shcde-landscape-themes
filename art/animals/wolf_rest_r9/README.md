# Wolf side-rest correction — 2026-10-08

L-28 OPEN. Current candidate: work/wolf_rest_r12/wolf_rest_r12.blend.
PROPOSED, not author-approved or installed. Author rejected the R8 front crouch.
Allow side-rest with head raised and belly/legs facing out; front-rest could
also be acceptable with correctly resting paws. This round implements SIDE
rest only, not a claimed corrected front-rest. Deer/stag lying states remain
required and are the next separate animal correction; do not close their gaps.

## Sources and protected work

Exact R8 input SHA491f8e137b0405fce748932e5f459b675927ee035a9916643a0603e6bec453ad.
Original wolf mesh/UVs/weights/materials/rest bones, all source clips, every
non-rest R8 action and arrow/pool art protected. Previous rest curves retained
as REJECTED_R8_NATIVE_<clip>/REJECTED_R8_GROUND_<clip>. Change only complete
LieDown, LyingIdle and Rise candidates. Existing death/attack/walk/runs unchanged.

The inspected Quaternius Wolf/Deer/Stag actions have no sit or lie clips.
Human-authored WildMesh bear motions are the donor: Trans_Stand_to_Lying,
Lying_Breathing_01, Trans_Lying_to_Stand. Original complete clips preserved,
including torso, four legs, neck and tail. Animal proportions and plantigrade
versus digitigrade feet differ: donor fidelity is not canine anatomy approval.
WildMesh bear CC BY4.0; wolf model CC BY-NC4.0. Exact sources/hashes/primary
licence evidence in ../downloads_r2/source_receipts.json and ../wolf_demo_fit_r1/.
All inputs credited/registered before use. No public binary redistribution.

## Correction and retained failures

R9: complete rest clips transferred through anatomical rest-relative mapping,
four fixed-length paw-target chains, level head direction and full-pose joins.
Body was held about10.5cm above the support plane; head too low. Preserve it.
R10: coupled paw/body support target and settling tail bring the torso about
1cm above ground, but restoring the standing neck direction leaves the head
low. R11 adds an explicit raised neck direction with a level head. All three
neck links contribute; model geometry unchanged. Review-scale and unscaled
meters must not be conflated. Saved R11 quarter-frame geometry passes floor/
p95 stretch but fails unit bone scale: drift max0.001983, threshold0.001.
Do not waive this failure or describe R11 as ready.

R12: after the complete IK solve, reconstruct the whole pose through the
original parent offsets and normalized global rotations with unit scales,
then derive native matrix_basis. This preserves original link lengths instead
of accepting tiny solver scale/shear. Key the projected pose and recompute
actual skin contact. Exact old/rest/source/prop signatures and every R8 action
are checked separately after reopening. Current numerical results belong to
rest_audit_r1.json; not a claim of clinical canine ROM or universal skin quality.

Descend: complete donor clip,15-frame full-pose standing join and15-frame rest
join. Rest uses the complete breathing clip. Rise uses the complete sourced
get-up, with15-frame whole-pose joins. Source30fps, frames123/127/151. Keep
original digit/toe local rest bindings; no toes/fingers remodelled or posed
individually. Paw endpoints, orientation and body support are separate from
floor clearance. Rest is not four standing paws plus a lowered body.

## Reproduce and review

Restore registered originals and exact private R8 checkpoint. Run headless
Blender5.2 --background --disable-autoexec --python-exit-code1 -t2 --python
tools/wolf_side_rest_r12.py. R9/R10/R11 are preserved failures/probes, not
required steps. Source-motion inspection render_animal_rest_source_r1.py has
some cropped heads; it supports body-motion inspection only, not full-frame
head/reference approval. Native candidate renderer checks every projected
body vertex stays within the frame. Do not use clipped reference images as
approved full-animal comparisons.

Run audit_wolf_rest_r1.py -- --scene work/wolf_rest_r12/wolf_rest_r12.blend.
It compares against the exact R8 scene, samples every quarter-frame, records
body-support height/head/paw landmarks, floor, skin stretch and scale. It fails
on missing curves, changed source/props/rig/skin, constraints or failing geometry.
Support and sole orientation remain anatomy diagnostics and visual review.
Run render_animal_reviews_r2.py -- --animal wolf --scene <same> --clips
LieDown LyingIdle Rise for the complete two-view sequence. For --pilot, first
copy the exact saved scene to work/wolf_rest_r12_pilot/wolf_rest_r12_pilot.blend,
assert byte-identical SHA256, and use that separate scene path. The existing
renderer reuses numbered PNG names in pilot/full mode: NEVER run both modes in
the same output directory, or the first five full-motion frames get overwritten.
The separate byte-identical scene path keeps both reviews intact. Ordinary
Python preview_animal_reviews_r3.py <render-directory> (or --pilot for the
separate pilot output) packages complete timed GIFs, not truncated snippets. Review previous failure and complete action at
several angles; author verdict required before further sprite export.

## Process hardening for future animal work

Identify hip/spine/chest/neck and all limb chains from the actual rest skeleton,
mesh weights and evaluated skin, not a bone name guess. Distinguish front
carpal/paw from rear hock/paw; preserve toes and digitigrade proportions.
Record which original library states actually exist. If borrowing another
species' complete motion, disclose it and inspect body, contact and shape.
A floor PASS only says the lowest sampled vertex clears ground: it cannot prove
resting body support or flat soles. Track weighted torso clearance independently
and show paw/neck geometry from multiple views. Level head orientation alone
does not raise the head's position. Recheck the completed model after whole-pose
native-length projection and every save; numerical gates do not certify realism.

## Saved review receipt

R12 passes 1,595 reopened quarter-frame samples with unchanged thresholds.
802 full sequence PNGs and 60 four-angle pilot PNGs; rendered at source30fps.
Full-action phase boards, complete-frame boards and four-angle rest/descent/rise
boards visually inspected; this is not a claim of authored canine validation.
All 9 published review images/GIFs are byte-hashed in review_receipt.json.
Private R12 scene copy hash-verified in Downloads. Failed R11 audit retained.
Run tools/check_wolf_rest_commit_r1.py <commit> after commit to check ACTUAL Git
blob bytes against the frozen recipe hashes, registry and audit identities.
Author must review the complete motion before approval/export. Deer/stag lie,
rest and rise remain required NEXT; do not substitute a wolf rest for cervids.
