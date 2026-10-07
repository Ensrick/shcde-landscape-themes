# Rocky terrain R1 and Earth 5% — 2026-10-06

State: **PROPOSED**, review previews only. No native tile export, installation,
runtime terrain mapping change or game acceptance. Houses remain paused.
Approved reference: R15 `d6fd152`; author "Grand" approves the shown sunlight
and grassy terrain appearance, not unrendered transitions or in-game results.

## Direction and protected inputs

Author: "rocky terrain now, which is just 10% grass coverage more rocks,
maybe a few larger ones"; then "For the regular earth we should do 5% grass
coverage maybe". This supersedes almost-bare Earth. Thin/Thick/Oasis remain
the approved R15 previews at 30/60/90% and are not rerendered or recoloured.

Both new fields use the same flat four-vertex ground, Poly Haven Dirt PBR
material at 4m texture scale, R8 half-size grass dimensions, original Medium
01/02 source maps, copied grass shaders and mild Diamond Sharpen 0.10 finish.
One common R15 sunlight preset applies to all five terrain families:
Sun12, sky1.65, skyRGB0.84/0.82/0.75, SunEuler40/0/-72 degrees, angle4 degrees,
Standard/None, exposure0, gamma1. Camera: elevation30, azimuth45 degrees.
There are no raised ground tiles or domed terrain surfaces.

## Original rocky objects

`tools/create_mediterranean_stones_rocky_r1.py` calls the unchanged original
R15/R14 generator for five shapes and its matte procedural limestone material.
An independent field seed26090624 creates192 starter stones and appends800:
768 small 0.070–0.23m, 24 medium 0.22–0.32m, eight larger 0.32–0.48m.
The few larger pieces are placed first. Appended exposed height is capped
at 3.5/5.0/7.5cm by category; all are compressed vertically to70% and buried
at least20% of width. Most stones are small fragments, not boulders.

Append seed26090624+16000; periodic best-of32 candidates with footprint
clearance, every third small addition near an existing stone. No grid or
per-tile margins. Every source shape, material setting, size and matrix is
recorded in the rocky source manifest. The legacy unidentified downloaded
stone blend remains unused. Source hash, authorship and dependency hashes are
registered in `docs/assets/landscape_assets.json`; credits preceded import.
Public art licensing remains the owner's decision, not presumed CC0/MIT.

Grass distributions use the R11 small-patch recipe, independent seeds26090632
for Earth and26090631 for Rocky:152 periodic centres, radii0.24–0.425m,
equal normalized-patch/uniform mixture, exponential weighted sampling without
replacement. Existing R8 fine-field source cache is reused. Coverage is
calibrated from rendered isolated grass alpha, not nominal root count.

All final colour pixels are rendered together in Cycles. Soil and grass
occlude buried rocks with shared shadows. Holdout diagnostic passes only
measure occlusion; they are never pasted into the colour image.

## Reproduction and review package

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_rocky_r1.py -- --type earth --samples 64
python tools/preview_mediterranean_rocky_r1.py
```

Prerequisites: verified Dirt/Medium01/Medium02 sources, frozen R1/R8/R11/R12
render helpers, R8 scatter cache and its matching R7 manifest, plus the local
R15 reference manifest/images. The scatter cache's source/helper hashes are
checked before use; see `tools/scatter_mediterranean_grass_r8.py` for regeneration.
These ignored review dependencies must be preserved/transferred with the art
workspace; a plain repository clone alone is not a complete source-art package.

Outputs: `work/mediterranean_rocky_r1/`, separate source manifests in
`work/mediterranean_rocky_r1_earth/` and `_rocky/`, and a review copy in Downloads
under **Byzantine Mediterranean Rocky R1**. Each source manifest lists inputs,
hashes, grass transforms, calibration, lighting and provenance. Summary links
the two manifests. Preview composition downscales once to512x256; detail crops
use the2048x1024 render directly. No sprite recolouring.

## Measured results and local inspection

| Family | Grass alpha coverage | Selected roots / 16m field |
|---|---:|---:|
| Earth | 5.0237% | 1,280 |
| Rocky | 9.9612% | 2,560 |

Both retain grass height5.88–12.04 native pixels. Isolated stone alpha covers
5.8784% of Rocky; grass obscures9.6475% of its robust stone footprint.
992 stones total; exposed heights0.58–7.5cm. Independent soil controls differ
from R15 by at most1/255, mean0.0000157/255. Exact grass shader, camera,
light and flatness checks pass, as do preflight/final source provenance gates.

Inspected full Earth render, paired native/source detail board, and five-family
comparison. Stones read as varied low limestone fragments, and grass/stone
overlap is visible in the source detail. Colour art is sunny with readable
ground grain. These are local inspection results; author review remains open.

Independent shuffled native neighbours, all macro frame variants, joins,
transitions, height/slope handling, runtime category routing and in-game
acceptance are **not** covered by this continuous-field proof. In particular,
L-11's old raised variants remain a separate unresolved runtime/export issue.
Do not label this preview an installed fix for that defect.
