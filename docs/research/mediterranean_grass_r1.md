# Shared-soil grass density preview — 2026-10-06

State: **PROPOSED**, review only. No native tile package or installation.

Author: "use our existing grass and just have it cover more or less";
"Sparse, medium and thick for our scrub, thick scrub and oasis ground
replacers all using this dirt as a base." Size was good; requested starting
with bright warm green, with the old medium grass as a colour reference.
Exact colour and density remain subject to this preview review.

## Inputs and retained appearance

- Approved sunny Dirt R5, candidate `1a2881d`, author "Excellent".
  Original Dirt albedo, roughness and normal maps at 4m period, normal
  strength 1; material saturation 0.9/value 1.12, roughness minimum 0.85,
  specular 0.12. Four-vertex plane at Z=0, no displacement.
- The existing Grass Medium 01 mid_c/small_b LOD1 and Grass Medium 02 a/b
  mesh objects. Same source names and height recipe as the earlier approved
  Oasis spacing preview R6 (`d22e577`); 10.64–21.80 native-pixel heights.
  Keep its existing vertical multiplier; no new blade reshaping.
- The same source textures, transparency, normals and roughness. Licences
  already verified and recorded in CREDITS.md (Poly Haven, CC0).
- No native game pixels are used in this new soil/grass preview.

The source-colour probe had dark green and straw clumps despite dead amount
zero. It is retained in `work/mediterranean_grass_r1/source_colour_probe/`,
not presented as the requested common green palette. The candidate assigns
a shared green ramp to **copied 3D material shaders**, using the original
blade texture luminance. Source files stay unchanged; no sprite recolour.
Ramp stops (linear luminance input, sRGB colour):

| Position | RGB |
|---|---|
| 0 | 34,57,12 |
| 0.12 | 68,108,24 |
| 0.40 | 110,151,43 |
| 0.80 | 156,178,72 |

## Density experiment

| Game surface | Preview label | Average clumps per tile |
|---|---|---:|
| Scrub | Sparse | 3 |
| Thick Scrub | Medium | 6 |
| Oasis | Thick | 12 |

These counts are trial choices, not author-approved final densities. Every
family shares the same material and plant size. Density increases by using
longer prefixes of one seeded 16x16m periodic best-candidate distribution.
No tile inset, grid snapping or rows. Roots cross individual tile boundaries;
the field extends beyond the camera so the preview has no clipped field rim.

## Render and verification

Headless Cycles, 64 samples, orthographic 30-degree elevation/45-degree
azimuth; full 2048x1024 render, native equivalent 512x256. Same R5 sun5,
world1.65/RGB0.84,0.82,0.75 and Diamond Sharpen0.10. Whole-field native
proofs are Lanczos downsampled once; source-render closeups show actual
pixels, not enlarged native pixels. No separate painted grass surface.

The renderer also produces isolated grass silhouettes for density checks
and a grass-hidden soil control. The composer checks all input hashes,
progressively increasing projected grass coverage, and agreement with the
approved R5 soil image. Results are in `checks.json`; these are not proof
of native tile joins or in-game correctness.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r1.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r1.py
```

Evidence: ignored `work/mediterranean_grass_r1/`, source renders, isolated
silhouettes, native proofs, matching closeups, soil control, input-hash and
placement manifest, checks, and `three_grass_densities.png`. A review copy
is in Downloads/Byzantine Mediterranean Grass R1. Old installed terrain,
trees, buildings and runtime remain unchanged. Pending: author appearance
review, independent tile variants/joins, transitions, native packaging and
installation from a frozen commit.
