# Reopened R11 scale failure

Actual saved R11, all three clips,1595 quarter-frame samples. Baseline skin,
rest rig, original/source action curves and arrow/pool geometry preserved.
Floor minima: LieDown +0.000407m, LyingIdle +0.001000m, Rise -0.000433m,
within existing -0.00401m tolerance. Skin p95 maxima1.167/1.121/1.185 <1.5.
Bone scale errors0.001819/0.001059/0.001983 exceed unchanged0.001 threshold.
The independent reopened runner correctly exits1. R11 remains FAILED.

Earliest defect: evaluated IK matrix→matrix_basis bake retains tiny scale/shear.
Candidate R12 rigidly reconstructs the complete parent hierarchy using original
local offsets and unit-scale rotations, then keys and rechecks actual skin.
It does not drop scales from the diagnostic or loosen its limit. Raw failed
scene, reports and renders retained. Reopened source preservation and complete
motion review remain mandatory; author has not approved this rest.
