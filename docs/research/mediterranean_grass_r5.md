# Grass R5 —30/60/90 cover and subtle tone variety, 2026-10-06

State: **PROPOSED**, no native tile export or install. R4 `e80ff98` remains
intact. Author: "The colors look good, but it's too monotone"; requested
slightly darker/lighter grass randomly scattered, and revised cover to
"about30 60 90". The R4 **base palette** is positively reviewed, not the
entire tileset accepted in game. Earth remains almost bare.

## Candidate

Thin Scrub targets30%, Thick Scrub60%, Oasis90%. Trial averages5.75/14.5/37
existing clumps per tile are measured against isolated grass alpha; counts
are not themselves coverage percentages. Use a one-percentage-point review
tolerance. Oasis and Earth retain R4 counts exactly. All R4 placement
positions, sizes, source meshes, soil, camera, light and original materials'
roughness/normal/alpha maps stay unchanged. Only Thin/Thick visible-prefix
lengths and a subtle 3D colour variation layer change.

The R4 luminance palette is unchanged. Each clump uses **Object Info Random**
on copied 3D shaders to drive a Hue/Saturation node after the palette:

| Parameter | Range |
|---|---|
| Value (linear shader colour) | 0.85–1.15 |
| Hue | 0.498–0.502 |
| Saturation | 1.02–0.98 |

These are modest changes around the same warm-green base;15% linear value
variation does not mean15% displayed pixel brightness. Every visible plant
keeps the same tone when shared between density families. Variation follows
individual objects, not whole tiles or painted sprite masks. Source texture
detail remains. Apply it to **all** palette-ramp nodes, including Blender's
`.001` name suffixes, for both diffuse and translucent shader components.
The first probe only matched the unsuffixed translucent ramp; it is retained
under `translucent_only_probe/` and superseded by the complete variation pass.

## Optional finishing, kept separate for review

The usual Cycles Diamond Sharpen0.10 and whole-field native downsample are
unchanged. A separate candidate uses Unsharp Mask radius0.6 native pixels,
35%, threshold2 after the native resize. It is blended using the renderer's
isolated grass alpha. Nonvegetation pixels must remain byte-identical to the
unfiltered native proof. This is an automatically rendered vegetation mask,
not manual sprite painting or colour randomization. The main density board
shows the current native proof; `optional_sharpening.png` compares the light
finish separately. Author has not yet chosen that finishing pass.

## Reproduce

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r5.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r5.py
```

R5 consolidates checked edits to frozen R1 rather than adding another nested
wrapper. It reproduces the R4 source/soil/scale/scatter profile, then adds the
per-object shaders. Source hashes, exact R4 placement/camera/light/base-palette
agreement, unchanged Oasis/Earth counts, coverage gates, approved R5 soil
control and nonvegetation finishing preservation are checked by the composer.
64-sample Cycles2048x1024 source proofs and512x256 native views are distinct.

Evidence: ignored `work/mediterranean_grass_r5/`, manifests/checks, source
renders and grass silhouettes, actual render closeups, native views,
`three_grass_densities.png`, `oasis_tone_variation.png` (same-density colour
comparison), `almost_bare_earth.png`, `optional_sharpening.png` and optional
native sharpened images. Download copies: Byzantine Mediterranean Grass R5.
Same verified CC0 sources in CREDITS.md; no downloaded source is modified.
Pending: author coverage/variation/finishing review, independent native tile
variants/joins, transitions, export and installation. Runtime/game, trees
and houses are unchanged.

## Measured result and visual review

The complete shader pass measures Thin29.51%, Thick59.35%, Oasis90.25%
projected cover; Earth0.09%. All targets pass within one percentage point.
Camera, lighting, base palette, placement/size sequence and Earth/Oasis
counts agree exactly with R4. Soil control differs by at most1/255 in one
channel (mean0.0000124/255). Input hashes and every nonvegetation-pixel
preservation check pass. Existing plant height remains13.84–28.34 native
pixels, with no further scaling.

Inspected `three_grass_densities.png`, `oasis_tone_variation.png` and
`optional_sharpening.png` after the complete rerender. The main board uses
unfiltered native proofs and actual source-render closeups. The fixed-density
Oasis comparison isolates the colour change from density. The finishing
comparison has current native proofs on the left and gentle sharpening on
the right. These are review evidence, not in-game acceptance.
