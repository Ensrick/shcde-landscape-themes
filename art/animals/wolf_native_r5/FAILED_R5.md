# R5 wolf rest/attachment failure audit - 2026-10-08

State: FAILED local geometry review; never exported/installed. R4 preserved.
The requested lying/rest action must support the intact body above z=0; the
arrow must enter the chest and follow it. Numerical baking is not acceptance.

Evidence: work/wolf_native_r5/native_states_r5.json and four-angle Cycles
pilot/render files; script tools/wolf_native_states_r5.py. Original preserved
source scene SHA830348bbfa980b7fb0d287cc7ce5a444ff519d5c697c390db54439ecdf9ed7a5.
LieDown/LyingIdle/Rise have minimum z about -0.072414m. PASS_SAMPLED labels
belong only to separate death variants, not rest. No threshold was relaxed.

Self-review by Astra: all20 phases per action viewed. Rest is recognizable
but over-folded hind limbs intersect the floor. The arrow floats above the
standing back. A root-only floor lift would hide the first issue by lifting
planted paws, so it is not chosen as the rest correction.

Earliest failures: the global body-height target omitted the fleshy limb
volume; four ankle targets alone do not establish full skin clearance. Arrow
geometry was converted through the current posed world transform after rest
construction, rather than a frozen source bind transform. Death pool used a
fixed XY position, leaving it alongside instead of underneath the corpse.

Correction R6: reduce the complete body-lowering target, solve all four chains
again with original lengths, then evaluate complete and fractional frames.
Freeze the original bind matrix before any pose/root target; use it for chest
arrow geometry. Position the pool from the actual final torso landmarks.
Keep R5 helper, scene and outputs. Reopen R6, compare original skin/rest/native
motion, floor checks and all angles. Paw sliding/reach, localized stretching,
phase joins, visual/author approval and native slot routing remain independent
gates. No claim of universal anatomical correctness or in-game verification.

R6 result: frozen bind fixes the attachment construction; reducing height alone
leaves -0.038649m floor penetration. Reopened anatomical diagnostic identifies
vertex5547, 100% LegFR3, not a torso or hind-limb vertex. The original visual
hypothesis above was wrong; preserve it as investigation history. R7 gives
front carpal orientation a geometric target and solves each elbow with the
two long links; hind legs retain three links. All link lengths remain fixed.
Native reference statistics in audit R2 were invalid because preserved raw
scenes have REST mode; R3 explicitly enables POSE and checks actual motion.
