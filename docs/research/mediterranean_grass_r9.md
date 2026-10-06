# Grass R9: loosely grouped Thin and Thick, 2026-10-06

State: PROPOSED preview; no native tile export or installation.
Baseline: R8 `33183fb`, retained unchanged.

Author: "That's good, for the thin and thick ones, can you clump them a bit
more so it's less spread out too thin?" This is positive feedback on the R8
preview's smaller plants, not acceptance of an installed tileset.

## Scope and method

Change Thin/Thick placement and recalibrate counts to about30/60% isolated
alpha coverage. Preserve R8 plant dimensions, source meshes/material maps,
copied green/dry shaders, dry seed/probability, camera, lights, finishing and
approved R5 sunny dirt. Earth and Oasis are unchanged images copied directly
from R8, recorded and verified by SHA-256. They are not newly rendered R9
families. Their actual placements are referenced from R8's manifest.

Reuse R8's61,440 fine periodic candidate roots. A continuous density field
adds38 Gaussian patches on the16m period, including contributions across
opposite edges. Seed26090609; radii0.48–0.85m; background weight0.18. Rank
candidates by exponential weighted sampling without replacement, then use
the required prefix for each changed family. There are no tile centres,
insets or per-tile empty margins. This selects more closely spaced roots
within loose patches while retaining scattered plants between them.

The plant identity, mesh, seeded scale/orientation and shader values for each
rendered index remain R8's; root locations change intentionally. Thin and
Thick share a nested ranked field. Calibrate actual rendered coverage within
0.5 percentage point; overlapping patches can need a different count from
even scatter. Keep R8's128-root visibility collections to bound scene flag
changes. Do not resize or manually cluster pixels after rendering.

## Reproduce and inspect

First reproduce R8 if its scatter cache, manifest or unchanged images are
absent. All source licences remain the same verified CC0 sources.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r9.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r9.py
```

Evidence: ignored `work/mediterranean_grass_r9/`; Downloads copies in
Byzantine Mediterranean Grass R9. The main board shows native fields plus
actual source-render closeups. `patch_distribution_comparison.png` shows
R8 left and R9 right for Thin/Thick only. No optional extra sharpening is
applied to this round.

Checks cover source hashes, measured alpha targets, unchanged plant heights
and source indices, camera/light/material settings, approved dirt control,
byte-identical Earth/Oasis images, and increased local coverage variation
in fixed32×32 source-pixel windows. The window metric describes patchiness;
it is not visual approval or a native-tile seam test. Actual native tile
variant joins/transitions still need separate export verification.

Author patch-distribution review remains pending. Game/runtime, installed
terrain, trees and houses remain unchanged.

## Results and visual inspection

Measured cover: Thin30.41% at8,642 roots, Thick60.19% at23,255 roots.
Oasis remains90.12% and Earth0.016% from the exact R8 images. Plant heights
remain5.88–12.04 native pixels. Dirt control differs from approved R5 by at
most1/255 per channel, mean0.0000111/255. Source/protection checks pass.

Window coverage standard deviation rises0.1401→0.2230 for Thin and
0.1326→0.2415 for Thick, consistent with increased local grouping. This
metric does not specify a subjective ideal distribution.

Inspected the native main board, source-pixel detail crops and R8/R9
comparison. The patch distribution is visibly less even, with clearer
bare-dirt areas between groups; Thick retains more connecting grass than
Thin. No repeated per-tile margin or rows were introduced. Final native
tiles and seam handling are still untested. Blender completed the changed
family/control render in about1min50s. State remains PROPOSED pending the
author's preview verdict.
