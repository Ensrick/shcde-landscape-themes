# Grass R3 — slightly warmer and brighter, 2026-10-06

State: **PROPOSED** palette refinement; no native tile export or install.
R2 (`7735314`) remains preserved. Author: "That's pretty good, can yellow
and brighten the grass a bit?" This is positive feedback on the preview,
not acceptance in game or a request to change plant size/density.

## Only change: copied 3D grass material palette

| Texture luminance | R2 sRGB | R3 sRGB |
|---|---|---|
| 0 | 48,82,17 | 65,92,17 |
| 0.12 | 94,147,35 | 123,161,36 |
| 0.40 | 145,188,63 | 169,202,65 |
| 0.80 | 182,206,98 | 201,219,99 |

Red increases relative to green for a modest yellow-green shift; green and
overall luminance increase too. This retains green living grass, rather
than replacing it with straw. Colour is applied on the copied 3D shaders
using the original blade-texture luminance. All source files are unchanged.
No image generation or manual sprite recolour.

R2 meshes, scale, seeded placements, counts, transparency, normals and
roughness are identical. Thin Scrub remains around36%, Thick Scrub78%,
Oasis98% visible grass coverage; Earth remains almost bare. Approved Dirt
R5, flat geometry, original PBR maps, camera, lighting and sharpening are
unchanged. Existing installation is untouched.

## Reproduce and review

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r3.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r3.py
```

The R3 renderer applies bounded literal replacements to frozen R2. The
composer retains R2's coverage and approved-soil checks, then verifies exact
placement/family/camera/light agreement with R2, nearly identical isolated
grass alpha, increased matched-pixel brightness and a higher red/green
ratio. Numerical checks supplement visual inspection, not author acceptance.

Evidence: ignored `work/mediterranean_grass_r3/`, manifests, original Cycles
renders and isolated grass passes, source-resolution closeups, whole-patch
native proofs, `three_grass_densities.png`, `almost_bare_earth.png`, and
`grass_colour_before_after.png` (R2 left, R3 right). Download copies:
Downloads/Byzantine Mediterranean Grass R3. The same verified CC0 Dirt and
Medium Grass entries in CREDITS.md apply.

Pending: author colour review, native independent tile variants/joins and
transitions, export and installation. R3 is not a game-ready atlas.

## Verified result

Matched grass pixels are11.97% brighter on Thin Scrub,12.89% on Thick Scrub,
and14.25% on Oasis. Red/green ratios rise from0.690/0.674/0.648 to
0.781/0.768/0.750. All placements/families/camera/lighting compare exactly
with R2. Coverage changes by less than0.001 percentage point; every original
coverage gate passes. Per-pixel grass alpha has small Cycles sampling
variation (mean absolute difference at most0.423/255); the composer checks
normalized image difference below0.3% and total coverage difference below
0.01 percentage point rather than requiring byte-identical stochastic alpha.
The initial0.02/255 per-pixel tolerance was too strict; it was replaced with
these documented area/image checks, with no geometry or opacity changes.
Soil control remains within1/255 channel value of the approved R5 image.
Inspected the three-density board and R2-left/R3-right native comparison.
Colour approval remains pending.
