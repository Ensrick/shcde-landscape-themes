# Grass R4 — revised coverage and warmer highlights, 2026-10-06

State: **PROPOSED**, no native tile export or install. Earlier rounds remain
intact. Author: "Make the oases90% Thick78% thin50%, and make the grass a
little brighter and warmer." This supersedes the earlier30–40/70–80/nearly
100% targets. Earth remains almost bare; the author did not change that rule.

## Candidate

Same existing Medium01/02 meshes and R2/R3 size, same continuous seeded
placement sequence, approved sunny Dirt R5, camera, light and sharpening.
Thin Scrub adds more existing plants; Oasis removes some, while Thick Scrub
and Earth's rare small tufts keep exactly their previous counts. No new
grass surface texture or painted ground fill. Palette changes remain on
copied **3D shaders** using original blade texture luminance. Source alpha,
normal/roughness maps and downloaded files remain unchanged.

| Surface | Target | Trial average clumps/tile |
|---|---:|---:|
| Thin Scrub | 50% | 11 |
| Thick Scrub | 78% | 24 |
| Oasis | 90% | 37 |
| Earth | almost bare | rare small tufts, unchanged |

Measure coverage from isolated grass-render alpha rather than declaring
counts to be percentages. The review tolerance is one percentage point
around the author's50/78/90 targets. Roots extend beyond the camera and
cross tile boundaries; no tile inset or grid snapping.

Shared warmer/brighter ramp (texture luminance position, sRGB colour):

| Position | R3 | R4 |
|---|---|---|
| 0 | 65,92,17 | 77,102,17 |
| 0.12 | 123,161,36 | 140,174,36 |
| 0.40 | 169,202,65 | 184,214,65 |
| 0.80 | 201,219,99 | 214,230,99 |

## Reproduce and inspect

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r4.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r4.py
```

R4 uses checked substitutions on the frozen R2 recipe. Cycles64 samples,
source resolution2048x1024, native512x256,30-degree elevation/45-degree
orientation. Whole-patch native downsample and matching actual render
closeups are separate evidence. Composer checks source hashes, coverage
targets, unchanged soil control, identical R3 placement prefix/camera/light,
unchanged Thick/Earth counts and increased brightness/red-green ratio on
matched Thick Scrub plants (the same density in both rounds).

Ignored evidence: `work/mediterranean_grass_r4/`, source renders and isolated
grass silhouettes, manifests/checks, native proofs, source-resolution
closeups, `three_grass_densities.png`, `almost_bare_earth.png`, and
`coverage_colour_before_after.png` (R3 left, R4 right). Review copies:
Downloads/Byzantine Mediterranean Grass R4. Same verified CC0 sources in
CREDITS.md. Pending author colour/coverage review, independent native tile
variants/joins, transitions, export and installation. No runtime/game,
tree or building files changed.

## Measured result

Thin Scrub49.22%, Thick Scrub78.07%, Oasis90.25%, Earth0.09% projected
coverage: every target is within the stated one-percentage-point tolerance.
Thick Scrub's matched grass pixels are9.94% brighter than R3; red/green ratio
rises0.768 to0.798. Exact placement prefix/camera/light agreement passes,
including unchanged Earth and Thick counts. Grass heights stay13.84–28.34
native pixels. Soil control agrees with approved R5 within1/255 channel
value (mean absolute difference0.0000105/255). Source hashes and coverage
checks pass; inspected source-resolution detail, native three-density board
and R3/R4 comparison. Artistic approval remains pending.
