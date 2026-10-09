# R1 transform failure — preserved, not shown or installed

Observed: the first Attack sample exceeded the zero-local-translation gate:
0.7242112853 m versus <0.0001 m. Blender exited before saving a candidate.
Source mesh and installed game were untouched. Failed helper is retained at
`tools/retarget_wolf_fit_r1.py`.

Cause: setting `pose_bone.matrix` serially uses the still-stale evaluated parent
matrix when deriving each child's local basis. Desired hierarchy matrices were
computed correctly, but setters did not see the new parent yet. R2 explicitly
uses `Bone.convert_local_to_pose(..., invert=True)` with the computed parent and
rest-parent matrices, assigns the local basis and then updates the graph.
Same per-frame translation gate must pass; no threshold is relaxed. Additional
finite/topology, multi-angle contact and motion review are still required.

Provenance preparation note: the first inspector invocation followed a failed
PowerShell inline registration command. Third-party sources were registered and
checked; the inspection helper was not yet in the recipe registry. Its original
output remains in ignored scratch; after registering exact LF helper bytes the
inventory is rerun. Avoid backslash-escaped quotes in PowerShell command arguments;
use literal here-string Python for structured JSON additions.
