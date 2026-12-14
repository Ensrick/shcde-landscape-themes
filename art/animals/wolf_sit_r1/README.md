# Wolf complete upright sitting candidate — 2026-10-09

L-28 OPEN; no game export/install. Author: “Ok, do it” in response to the offered
sit-down, calm seated idle, stand back up, complete and from multiple angles.

## Source and protected behavior

Start from work/wolf_rest_r16/wolf_rest_r16.blend, SHA-256
623b1a9aa7636a1f083b2a66576e0cc062ae36036fcd881d85b854c2174095bc.
This actual saved source has177 actions, including original donor actions and
the retained correction copies; preserve every original curve. Preserve all
original mesh topology, positions, UVs, groups/weights, bone hierarchy/rest
matrices and material appearance. Approved NATIVE_LieDown/LyingIdle/Rise and
their contact actions are not upright sitting and must not be repurposed.

Motion donor: already credited WildMesh3D Bear Animated.fbx (CC BY4.0), native
Trans_Stand_to_Sitting (121 frames), Sitting_Breathing_01 (152 frames),
Trans_Sitting_to_Stand (152 frames), original30fps. This is adapted motion from
a different species, not an existing wolf sitting clip. Quaternius CC0 wolf
standing pose supplies protected standing/foot orientation. WildMesh realistic
wolf demo remains CC BY-NC4.0; existing distribution constraints remain.

Original recipes by Astra (ChatGPT Codex), directed by project author; public
licence undecided. Every used model/map/recipe is byte-checked against
docs/assets/landscape_assets.json before execution. No new imported image asset.
Reference discovery: Charles Barilleaux's photograph [Sitting Wolf](https://commons.wikimedia.org/wiki/File:Sitting_Wolf_(8505326029).jpg)
is CC BY2.0 per the photographer/Commons licence record. Page consulted for
reference discovery only, not downloaded, imported, baked or claimed as a
reviewed full motion source. Human donor material renders are inspected locally.

## Reproduction and review gates

Use Blender5.2 headless, --disable-autoexec --python-exit-code1 -t2.
Run tools/wolf_sit_r1_prepare.py only to reproduce preserved failed R1. Read
FAILURE_REVIEW.md before any correction. R2/R3 are preserved failed intermediates. Current full-source successor recipe is
tools/wolf_sit_r6_prepare.py, output work/wolf_sit_r6. R5 is a separate
diagnostic key-pose probe; R6 adds subdued native canine idle motion.

Use tools/wolf_sit_r6_render.py -- --scene work/wolf_sit_r6 --pilot for separate
60-frame four-angle pilots, then the same command without --pilot only after
audit/visual review. Full rendering refuses a failed original quarter-frame
skin gate. --scene is the directory containing the frozen prepare.json.
tools/wolf_sit_r1_inspect.py -- --scene work/wolf_sit_r6 attributes low vertices
to actual skin weights and reports original skeletal landmarks.
tools/wolf_sit_r1_package.py --scene work/wolf_sit_r6 --pilot creates pilot
phase sheets; without --pilot creates complete30fps two-angle GIFs and the
joined sit-down/idle/get-up. Use --out for the separate Downloads review folder.

The action overlay uses complete donor frames and native-length no-stretch paw
IK, not individual unrelated posed joints. R6 limits torso rotation to55% of
donor relative standing rotation and pelvis translation to86%, maintains forepaw targets, retains standing
ankle world orientation, and gradually supports the longer tail behind the
haunches as the source pelvis descends. Unit-scale pose bake and quaternion
hemisphere continuity avoid scale drift and interpolation flips. Full-body
smooth joins complete transitions without editing original source actions.

Reopened geometry/177 curve preservation, every-quarter-frame floor/edge95/
native-scale checks, actual paw skin/bone targets, boundary/loop continuity,
framing and complete decoded GIF timing are distinct evidence. Numerical checks
do not certify canine anatomy or all self-collisions. Author visual approval
and exact native sitting request mapping remain pending. No issue closes here.

## Process hardening: full paw semantics and separate support checks

Each canine hind limb has thigh, shin, metatarsal/hock, ankle and native toe
descendants. A free three-link endpoint solve can choose the wrong bend even
when every limb retains its length. Solve thigh/shin to an explicit raised
hock and preserve the downward/forward metatarsal relationship. Start from the
complete source motion and adapt targets, not unrelated poses.

When an ankle is moved, restore ALL native paw/toe descendants from their
protected standing local relationships; changing only the ankle leaves digit
skin at old world poses. Use actual per-vertex weights to attribute the floor
minimum, and check each front paw skin independently. A global floor correction
can hide a malformed tail/hock/toe by lifting an entire animal: it is never a
support or anatomy pass. Keep original unit-scale/edge/floor gates, add an
independent paw support gate and visible review-only ground, preserve failed
trials, and then inspect complete multi-angle movement before sharing.

## Current full-motion source and frozen baseline cache

The R6 candidate adds NATIVE_SitDown, NATIVE_SittingIdle, NATIVE_SitRise plus
matching GROUND actions, leaving all177 original actions byte-equivalent at
the curve level. The prepared source has134/152/177 frames at30fps, including
complete joins and recovery. SittingIdle adds the entire artist-authored
Quaternius wolf idle on this SAME target skeleton, retimed to the seated loop,
with12% maximum additive local position/rotation differences and a smooth
sin(pi*phase)^2 envelope. Both endpoints are exactly unlayered, preserving
seated joins. Unit bone scale is retained; no raw finger edits or mesh changes.

R4_BASELINE_METADATA.json is a verbatim copy of the verified historical R4
record. Its exact byte hash is pinned by R6, and its original action signatures
are bound to the exact protected R16 scene SHA. In a new isolated workspace,
copy this record to work/wolf_sit_r4/prepare.json ONLY if that file is missing.
Do not overwrite another session's record or rebuild it under a newer registry
and expect the historical byte hash to match. This reuses original baseline
signatures, but R6 still computes and compares ALL177 actual candidate action
curves before saving; the renderer independently checks the saved scene.

For a current reproduction, restore the protected R16 scene and credited assets
from the exact approved local source package (SHA above), install the recorded
Blender version, restore the cache metadata, and run R6 prepare/render/package.
Historical failure recipes and their full receipt finalizer are campaign
evidence, not prerequisites to re-create the current action or generic tools
for a new animal. tools/wolf_sit_r6_finalize.py additionally pins the local
failed-trial receipts when freezing this campaign. Current render audit and
image manifests are independently usable without re-running failed poses.

## Current successor: R7 continuity correction

Use tools/wolf_sit_r7_prepare.py after reproducing R6; its prepare.json pins the
exact predecessor scene and failed continuity receipt. It preserves all177
original actions and mesh state, smooths the seated loop endpoint with a full
pose closure, and retimes the full get-up to205 frames. New actions therefore
have134/152/205 frames at30fps. R6's original whole-source adaptation is unchanged.

Run tools/wolf_sit_r7_continuity.py, then tools/wolf_sit_r6_render.py with
-- --scene work/wolf_sit_r7 --pilot. Inspect all four-angle material pilot sheets.
Run the same renderer without --pilot, then tools/wolf_sit_r1_package.py with
--scene work/wolf_sit_r7 --out pointing to a NEW review folder. Finally run
wolf_sit_r7_finalize.py with --scene and --review; it requires the unchanged
continuity gate to pass. R6 full output remains historical, not accepted output.

R7 saved audit result: 1,955 quarter-frame samples; minimum visible skin floor
+0.38995mm, maximum p95 edge stretch1.148333 (limit1.5), native scale error0,
maximum seated forepaw minimum-surface height7.90582mm (limit35mm). Both clip
joins differ by less than0.00000028m at skin vertices. Unchanged continuity
checks pass: seated loop exactly0 skin difference, standing cycle difference
0.000000121m, get-up maximum4.19540 degrees per quarter-frame. These are saved
measurements, not author acceptance or full collision proof. New review folder:
Downloads/Byzantine Wolf Sitting R2; earlier R1 contains the failed R6 candidate.

The pinned R4_BASELINE_METADATA.json intentionally has a -text Git attribute:
its original CRLF bytes are part of the historical SHA, so automatic LF
normalization would invalidate the reproduction cache. Recipes use frozen LF;
current result receipts are parsed records, not byte-pinned source caches.

## Current author verdict — 2026-10-09

“That looks good. What’s next?” approves the shown complete R7 upright sit-down, calm seated idle and get-up sequence. Exact scene/GIF hashes and scope: AUTHOR_APPROVAL_2026-10-09.json. State3D-APPROVED; native export/routing, installation and live acceptance are still open. Frozen proposal receipts and previous failure records remain unchanged.
