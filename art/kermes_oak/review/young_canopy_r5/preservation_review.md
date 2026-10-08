# R5 mature preservation check review

L-26 remains OPEN. R5 is PROPOSED; no export or install. Same-agent review,
2026-10-08; no independent reviewer or live game evidence.

## Observed failure / requirements

The initial preview stopped at45deg pose1: full-scene mature RGB bytes differed
between R4 and R5, although its alpha and projected root were identical.
Requirement: prune younger branch families and their attached leaves without
additional scaling; mature geometry, shape/action data, materials, UVs, pivots,
lighting and installed art must remain unchanged. Wind and lifecycle selectors
must be coherent. Artistic approval and game behavior remain separate gates.

The failed preview recipe and assertion are preserved in ignored work/
kermes_oak_young_r5/. Historical R4 scene and renders were not overwritten.
Their hashes, and the candidate hash, are in manifest.json. Evidence was
collected after both complete renders; no source/render writer was active.

## Audit and reproducer

Reopened candidate checks compare original mesh data, all shape keys/actions,
UVs, material networks, light/world configuration and original matrices. Mature
and withered mature have no visibility modifiers. Source vertex order/topology
is verified before applying whole-branch masks to younger ages. All49 fractional
poses of all16 changed lifecycle meshes remain finite and above ground; selected
standing vertices exactly retain original wind deformation.

The native-scale review renderer places four ages in one scene. Light paths can
bounce between objects. Changing younger crowns can change mature RGB even
when mature data is identical. Hiding all younger geometry while retaining the
same camera/lights gave exact mature RGBA at the initially failing view/pose.
This is the controlled cause isolation; full-scene metrics are recorded in
full_scene_mature_diagnostic.json. The effect is confined to RGB, not alpha/root.

Finding: high confidence, review-gate scope error, not a mature model regression.
The original assert in the failed preview recipe required unrelated neighbours
to have no illumination effect. That exceeds the intended preservation scope.

## Correction and regression

Keep exact full-scene alpha and pivot checks for ALL100 view/pose pairs. The
isolated200-render comparison showed79 exact pairs; the other21 differed at
only1–2 pixels, by exactly one final8-bit step. At most0.00002018 mean absolute
RGB byte difference per active pixel. Some one-step alpha differences occurred
in isolation; the full-scene alpha comparison remained exact across all100.

Thus the second exact isolation assertion also failed. Preserve its recipe in
work/kermes_oak_young_r5/failed_isolation_preview_recipe.py.txt. Rendering cannot
be assumed perfectly byte-deterministic at final quantization. This explains
why a single isolated pair passed but a larger render batch did not.

Retain exact model/data preservation and full-scene alpha/pivot checks. Bound
isolated differences to ONE byte step on fewer than0.01% active pixels; larger
or more widespread differences stop preview generation. Report actual byte
identity false, retain per-pair metrics, and do not modify comparison pixels or
relabel the original failure. A two-step byte change or excess pixel count is
outside the guard. This numerical allowance applies to the isolated diagnostic
only, never to model geometry/UV/material/action/light checks. Source provenance
is checked afresh by the final preview helper after recipe updates.

Use tools/check_young_oak_mature_r5.py then tools/preview_young_oak_r5.py.
Acceptance matrix: protected model/raw geometry/action/light PASS in checks.json;
full-scene alpha/pivots and isolated RGBA outcomes in review.json; authored
branching appearance, fall/contact appearance, native timing/export and live
growth/harvest behavior PENDING. No issue closure or deployment is implied.
