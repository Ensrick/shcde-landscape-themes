# Grass R2 — corrected density targets, brighter/larger plants

State: **PROPOSED**, not exported as native tiles or installed. R1 (`db417d9`)
is retained unchanged. This round addresses the author's R1 feedback.

## Author direction, 2026-10-06

"The grass looks a bit dark and it's not very big." The final corrected
coverage direction is **Thin Scrub 30–40%, Thick Scrub 70–80%, Oasis nearly
100%**. Earth is **almost bare**, with "a bit of a blade or plant here and/or
there". The superseded instruction assigning 30–40% to Earth does not apply.

## Candidate changes

All four surfaces use the original approved Dirt R5 material, geometry,
camera, lighting and light sharpening. No painted green ground layer, new
grass mesh or image generation. The existing Medium 01/02 grass is enlarged
**uniformly by 30%** as a trial response to the size feedback. Warm-green
colour comes from the same texture-luminance ramp method on copied 3D
materials; the ramp is brighter than R1. Normal, roughness and alpha maps
and original downloaded files are preserved.

New ramp stops (luminance input, sRGB colour):

| Position | RGB |
|---|---|
| 0 | 48,82,17 |
| 0.12 | 94,147,35 |
| 0.40 | 145,188,63 |
| 0.80 | 182,206,98 |

Density is tuned from isolated grass-render alpha, rather than treating
clump counts as percentages. Prefixes of one continuous, periodic seeded
16x16m field preserve increasing density without rows or individual tile
insets. Earth uses only occasional existing small_b tufts. Grass crosses
tile boundaries; the review field extends beyond the camera.

Exact counts, placements, source hashes and settings are in `manifest.json`;
measured coverage, brightness, heights and approved-soil control agreement
are in `checks.json`. Alpha coverage describes the projected visible grass
silhouette, not a botanical measure of roots or fertile ground. Appearance
still requires author review even when the percentage gates pass.

## Review and reproduction

Headless Cycles, 64 samples, orthographic 30-degree elevation/45-degree
orientation. Source renders 2048x1024; native whole-field proof 512x256.
No change to the approved R5 soil maps, texture scale or sunlight. Separate
grass silhouettes allow coverage measurement. Grass-hidden soil is compared
to the approved R5 image. Source inputs are SHA-256 checked before composing.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r2.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r2.py
```

The R2 renderer applies checked replacements to the frozen R1 recipe. A
failed coverage check requires another density pass; do not label that output
as satisfying the target. Earlier passes must be retained as probes.

Evidence: ignored `work/mediterranean_grass_r2/`, source renders, isolated
grass silhouettes, matching native views and high-resolution closeups,
`three_grass_densities.png`, `almost_bare_earth.png`, manifests/checks. Review
copy: Downloads/Byzantine Mediterranean Grass R2. Licences remain the verified
CC0 entries in CREDITS.md. No game, runtime, tree or building files changed.
Pending: author colour/size/coverage review, native tile variants and joins,
transitions, export and installation from a frozen commit.

## Measured result and review

| Surface | Projected grass coverage | Coverage target result |
|---|---:|---|
| Earth | 0.09% | almost bare |
| Thin Scrub | 35.53% | within30–40% |
| Thick Scrub | 78.07% | within70–80% |
| Oasis | 98.25% | nearly full |

Existing grass height range becomes13.84–28.34 native pixels; Earth's rare
small tufts are14.00–14.65px. The grass-hidden soil control agrees with R5
within1/255 channel value (mean absolute difference0.000013/255). All source
hash and coverage checks pass. Inspected the native-scale comparison and
source-render closeups, including almost-bare Earth. Dense grass naturally
has more overlapping foliage and shade; the shared material is unchanged
between families. This is a visual review candidate, not author acceptance
or proof of independently shuffled native tile joins.
