# Deer and stag forelegs — complete review scope R2

Author approved the isolated R3 deer Idle/Walk correction on 2026-10-10:
“Good, keep going and fix the same issue in the rest of the deer and stag
animations, then update the review app so I can see them all.” That approval
does not automatically approve these new clips or native game integration.
L-28-LEG, L-28-ANIM and C-LAND-03 remain open.

## Complete scope

Each adult species has eleven clips in the app: Idle, Idle_2, Idle_Headlow,
Walk, Gallop, Eating, LieDown, LyingIdle, Rise, Death and ArrowDeath. Eight per
species are new candidates; three per species retain exact approved R4 action
curves and exact previous review media. All other animal/fawn media remain
unchanged. This is an offline animation correction; no runtime, atlas, game
files, installer or desktop action.

The read-only inventory reproduces the failed three-link foreleg solver in
both species. Standing/gait rotations reached approximately 13–30 degrees per
quarter frame despite smooth donor hoof motion. Approved resting motions reach
only about 0.65 degrees per quarter frame and already preserve folded limbs.
No quaternion-sign-only fix would solve the reported problem.

## Candidate method

Use the author's approved R3 fixed-length foreleg solver on the six standing,
grazing and gait actions. Preserve the original full-body source action, change
only eight foreleg quaternion tracks, bake quarter frames, and recalculate
contact against actual skin. The hoof rotation uses 30% of the cartoon donor's
rotation amplitude. Preserve mesh, UVs, weights, rest rig, materials, antlers and
all original actions. Original saved inputs are retained.

Head-lowered source goals can slightly exceed the realistic model's fixed leg
reach. Project only an unreachable ankle target onto the measured reachable
sphere, leaving a 6mm bend margin. Record the displacement at every sample;
reject a displacement above 6cm. The actual selected displacement is recorded
in VERIFICATION.json. No bone lengthening or scaling is allowed.

The baseline full-body grazing pose already requires about 12.3cm of floor
correction. Compare new contact lift against that original same-frame skin,
rather than applying the R3 Idle/Walk-only 12cm limit to unrelated grazing.
Allow at most 3cm additional correction above the original body requirement,
while retaining the existing 12cm allowance for ordinary poses. Audit actual
saved skin floor independently; this does not certify a failed original pose.

For death, keep the existing whole-body fall duration and folded pose. Do not
force standing IK on falling limbs. Smooth only the eight local quaternion
tracks with a normalized hemisphere-aware Gaussian, sigma one source frame,
radius three frames, at quarter-frame intervals. Blend out over the first/last
two frames to preserve endpoints; refit the contact-root action with no more
than 7.5cm correction. Arrow and blood meshes, materials, attachments and blood
growth action remain intact. Death and ArrowDeath use the same corrected body
and contact actions, with a one-second review-only corpse hold.

## Frozen scripts and reproduction

All helpers are registered before execution with exact LF byte SHA-256, author,
source and UNDECIDED public recipe licence in the asset registry and CREDITS.
Use headless Blender 5.2, `--threads 2 --python-exit-code 3`; output directories
are deliberately single-use. Never edit an executed helper.

1. `tools/deer_leg_timing_r2_inspect.py`: original full/rest inventory.
2. `tools/deer_leg_timing_r2_build_v3.py -- --animal deer` and `stag`:
   selected standing/gait candidates under `work/deer_leg_timing_r2/<animal>/candidate_v3`.
3. `tools/deer_leg_timing_r2_death_v3.py -- --animal <animal>`: fall correction
   and complete eleven-clip routing manifest/saved scene.
4. `tools/deer_leg_timing_r2_audit_v2.py -- --animal <animal>`: reopen baseline
   and candidate, eighth-frame skeleton and quarter-frame skin checks; preserve
   exact original actions and geometry. Numerical passes are not visual approval.
5. `tools/deer_leg_timing_r2_render_v2.py -- --animal <animal> [--pilot]`:
   fixed two-angle complete action renders, bounded whole-clip camera envelope.
6. `tools/deer_leg_timing_r2_package_v3.py`: encode all sixteen changed clips,
   verify complete frame counts, retain other fifty-eight clips exactly, stage
   the full 74-clip app in Downloads. Verify before replacing the old app.

The old app/media/receipts and approved source scenes are retained. R2 app code
adds correct revision identity and archives notes bound to old video hashes;
changed videos start unreviewed. Do not transfer an old verdict to a new SHA.

## Retained failed trials

The first broad builder stopped on a head-low donor target beyond the measured
leg reach (deer frame21.5, stag frame22.25), without saving a candidate. V2 adds
bounded target projection. Deer V2 then stopped on the generic 12cm root-lift
limit in Eating, even though the preserved body requires the same lift. Stag
V2 was interrupted after identifying that broader contact-contract mismatch,
not reported as a passing scene. V3 records the original skin contact requirement
and applies the additional-lift bound described above. Frozen scripts/logs and
exact run status are retained; failed trials are never promoted.

## Sources, review and remaining work

WildMesh 3D DEER demo (CC BY-NC4.0), Quaternius Deer/Stag donor clips (CC0).
Primary source and original FBX/texture SHA-256/licence evidence are in
`../downloads_r2/source_receipts.json` and `docs/assets/landscape_assets.json`.
Original recipes by Astra (ChatGPT Codex), directed by the author; no new
download. Personal preview only; no new distribution permission is inferred.

Review normal speed at both angles first, then slow playback and frame stepping:
hoof landings, bend direction, gait/feeding cadence, loop join, preserved rests,
whole fall, chest arrow and blood contact. Existing localized hindquarter/folded
skin stretch risks remain documented; a percentile does not certify them away.
Fawn correction, native animation-bank mapping, facings, atlases, runtime and
in-game testing are separate remaining work. Do not close this issue without
corrected-version author verification.

The initial packaging invocation refused an already-existing generic R2 folder
before writing. The selected V3 packager uses the separate Forelegs R2 folder;
no earlier preview is overwritten. Final verifier is `tools/deer_leg_timing_r2_verify_v2.py`.
