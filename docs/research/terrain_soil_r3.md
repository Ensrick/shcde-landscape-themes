# Darker shared soil R3 - 2026-10-06

## Author verdict - 2026-10-06

Author: "Perfect! That covers basic ground, we have more to go though."
Basic-ground R3 preview appearance approved at `29c682c`: shared darker soil,
five cover families and retained R2 finish. Freeze this appearance as the
reference while exploring other terrain elements. Native tile packaging,
transitions/neighbours, runtime shading and in-game acceptance remain pending.
The PROPOSED wording below describes the round before this verdict; no install
or ACCEPTED in-game state is implied by preview approval.

State **PROPOSED**, preview only; no export or installation. Baseline finish
`e4e69af`. Author: "I think thick is good, the dirt texture under all of them
is perhaps too bright". This is approval of the shown Thick finish, not native
tile neighbours, a final package or in-game acceptance.

R3 retains every R2 sharpening/contrast parameter, source map, placement and
coverage target. Darken only the exposed soil in all five families with one
common recipe, preserving solid grass and stone pixels exactly.

## Reproduce

```text
python tools/finish_mediterranean_soil_r3.py
```

Needs existing frozen R2 finish and Rocky R2 sources/manifests, NumPy/Pillow.
Outputs ignored `work/terrain_soil_r3/` and Downloads/**Byzantine Terrain Soil R3**.
Source assets/provenance are checked in every family; baseline RGB file hashes
must match the frozen R2 outputs before modification. No new imported art or
generative images. Manifest includes actual input and output hashes.

Rendered3D grass and visible-stone alpha are each downsampled once to512x256.
Approximate soil coverage is clip(1-grass-stones,0,1); no hand-painted sprite
mask. Offset is-14 image values times this soil coverage. Bound its magnitude
by the smallest RGB channel before rounding a single integer delta applied to
all three channels. This preserves channel differences and introduces no new
channel clipping. Existing R2 clipping is not undone. Antialiased mixed pixels
change proportionally; solid-cover pixels with soil<=0.001 remain byte-identical.
This is a review finishing layer, not a change of the3D PBR soil material itself.
Its mask approximates soil coverage rather than supplying a true material-ID AOV.

No further spatial filtering or resampling of finished RGB. Alpha and dimensions
are unchanged; RGB deltas are bounded[-14,0]. Existing R2 native sharpness stays
nearly unchanged. Finite-field outer reflection, future overscan and mixed-family
transition/native tile checks remain as described in terrain_finish_r2.md.

## Results and inspected evidence

| Family | Whole-field mean luma R2 / R3 | Solid grass/stone pixels unchanged |
|---|---:|---:|
| Earth |172.76 /159.04 |53 |
| Rocky |170.37 /157.95 |3,672 |
| Thin |153.34 /143.67 |1,972 |
| Thick |134.04 /128.71 |8,052 |
| Oasis |120.13 /119.03 |40,518 |

Exposed Earth dirt is approximately8% darker; vegetation-dense Oasis changes
only0.9% in total mean luma. There are no fully exposed>=0.95 soil pixels in
the Oasis field, so its exposed-ground statistic is null rather than an empty
mean/NaN. All five provenance, baseline-hash, dimensions, unchanged alpha,
solid-cover preservation and equal-channel delta checks pass.

Inspected all-family field and native crop before/after. Soil is a little richer
and darker while vegetation retains the approved sharp finish. Author review
of this darker soil remains pending. More source plant/mineral types remain
separate optional experiments, not additions in R3.
