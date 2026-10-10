# Bear locomotion drift — 2026-10-10

Author: “why doesn't the bear run in-place? I worry in-game that will result
in broken movement where his position doesn't match the animation”. Scope:
correct offline locomotion first; no game installation or runtime change.

The current review's Run is the original WildMesh3D human-authored clip.
The static camera in tools/animal_completion_r2_render.py renders the complete
translated mesh. Neither that renderer nor animal_native_actions_r2_prepare.py
normalizes horizontal movement. The latter adds only CONTACT_ROOT Z floor lift.
Measured world travel: Walk 1.75032 m over 51 frame intervals; Run 4.37580 m over
17 intervals, at 30 fps. Both reset that travel at loop wrap. This is a confirmed
offline defect for the intended in-place sprite review, not a measured game bug.

The animal frame-table runtime accepts cropped atlas rectangles and pivots, but
its README explicitly leaves source scale, ground anchor, native phase mapping
and shadows unverified. These animals are not exported/installed. A valid frame
table alone would not remove root motion or match foot cadence to game speed.

Acceptance: remove accumulated horizontal object travel in world space; retain
all native body/leg poses, vertical bob, source timing, CONTACT_ROOT floor lift,
geometry, UVs, weights, rest bones and existing actions. Use fixed camera/scale
and ground anchor throughout both loops. Preserve all 72 other app clips,
including the now author-approved adult deer/stag R2. New bear media starts
unreviewed; old SHA-bound notes remain archived. Game-speed/stride matching,
directional atlas pivots and author game acceptance remain separate open gates.

First invocation lacked the Blender `--` argument separator and exited before
opening a source. Corrected invocation uses an explicit `--` even with no options.
First candidate failed the original mesh/anchor gate: 1.75045 m mesh error,
1.75032 m remaining Walk drift. It incorrectly used CONTACT_ROOT as the rig's
immediate parent. Actual chain is CONTACT_ROOT -> Bear_Animated -> RigRoot;
the intervening imported transform rotates/scales object location coordinates.
Do not edit or promote that candidate. V2 uses the actual parent's world matrix
and matrix_parent_inverse, then applies the same unchanged world-space gates.
Failed baseline/source/helper and candidate remain preserved in work/bear_inplace_r1.

Required final export gate: measured horizontal loop drift below 10 micrometres,
unchanged translated-source mesh/bone poses, floor check, complete-motion review,
and world ground origin projected through the same camera for each cropped frame.
Do not center each frame on its changing bounds or flatten the body to suppress
bounding; that changes native gait. Keep closing endpoint as an audit/render
sample, omit its duplicate from loop playback. Final numerical and visual
results belong in SAVED_AUDIT.json and README.md, not this failure baseline.
`Render V2` produced all140 PNGs, then failed serializing NumPy float32 ground-marker coordinates. Frozen failed helper/images retained. V3 casts marker coordinates to Python float and exercises JSON serialization before rendering each view; fresh render_full_v3 output, no source/action changes. Packaging uses the existing isolated imageio-ffmpeg tooling path rather than assuming a globally installed module.
