# Terrain shadow/readability R6 — 2026-10-07

**PROPOSED, preview only. Installed landscape 0.2.7 is unchanged.** The author
liked the muted red-brown R5 soil colour, then reported harsh shadows/dark spots
and grass resembling thick plants. The latest request adds fewer stones and
more grass on Rocky, and a few stones on regular Earth. Keep earlier source
fields, exports and installation receipts as distinct checkpoints.

## Diagnosis before changing the lighting

At the same native 512×256 resolution, no raw Thin/Thick/Oasis render pixels
have weighted sRGB luminance below 55. The R5 finishing pass creates 3.23%,
5.34% and 2.95% respectively. Its high-frequency/local detail enhancement and
negative soil grade amplify shaded foliage/soil into dark specks. This shows
an enhancement problem; it does not prove the physical lighting is ideal.

R6 uses unchanged Sun12, sky1.65, four-degree sun softness, camera, PBR maps,
source grass palette and shader grain. A controlled finish-only comparison
therefore isolates the image-processing contribution from geometry/lighting.

## Controlled finishing change

`tools/preview_terrain_shadow_r6.py` downsamples each complete 2048×1024 render
once to 512×256. It does not blur the source RGB. Blurred luminance is used only
to estimate enhancement residuals; rendered 3D grass alpha controls their gain.
No manually selected or painted vegetation mask is involved.

- Shared contrast remains 1.16 about luminance 155.
- Fine enhancement gain is 1.6 on bare soil, 1.0 near grass; local gain is 0.9
  and 0.4 respectively. The detail delta cap is 32 and 20 respectively.
- Grass neighbourhood weight is `clip(alpha + 2*blur(alpha,0.65),0,1)`.
- The R4 negative soil RGB grade fades in deep shade, with
  `clip((finished_luma-60)/65,0,1)`. It still applies fully above 125.
- The author's liked R5 red-brown hue delta `[16,-4,-7.46]` remains shared
  across all families. Its common gamut limiter preserves luminance before
  integer rounding. Mixed pixels use actual grass/visible-stone coverage.

Dark-pixel fractions in the finish-only comparison become Thin0.56%, Thick1.06%,
Oasis0.34%. This is a readability diagnostic, not a target to erase all shadows.
Soil/stone shadow pixels can brighten where the old negative grade crushed them;
the common palette is retained in midtones, rather than every pixel staying exact.

## Separate source probes

`tools/render_terrain_shadow_r6.py` reuses the frozen registered R3 assembly,
verified Poly Haven CC0 Dirt and GrassMedium01/02, and original R2 limestone
geometry/material helpers. No new downloaded source or unidentified legacy stone.
The code and its hash are registered before use; CREDITS.md records the author.

| Family/probe | Projected grass coverage | Rendered stones | Change |
|---|---:|---:|---|
| Earth | 2.076% | 48 | Few stones; 32 small,12 medium,4 larger |
| Rocky | 9.963% | 600 | Down from992; 470 small,121 medium,9 larger |
| Thin slender trial | 25.058% | 192 | Tufts 20% taller,10% narrower than R4 |

Rocky stone visibility falls from9.71% to5.81% of the field; Earth stones cover
0.22%. They remain buried 3D meshes under the real vegetation holdout. Rocky10%
is a proposed working choice, not a new approved target. Thin25/Thick55/Oasis80
are retained in the finish-only comparison. The slender mesh trial is Thin-only;
do not silently carry it into Thick/Oasis before review.

R6 source manifests inherit older R3 descriptive fields, including the uniform
1.25 base multiplier and the old2/5 coverage prose. For this round use the
review manifest's per-axis `grass_axes_relative_to_r4`, measured coverage and
rendered-stone counts; do not infer R6 targets or anisotropic sizing from that
legacy prose. Slender final axes relative to installed are1.125/1.125/1.5.

## Reproduction and evidence

From the repository root, use headless Blender, sequentially:

```powershell
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_shadow_r6.py -- --type earth --samples 64 --family earth --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_shadow_r6.py -- --type earth --samples 64 --family rocky --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_shadow_r6.py -- --type earth --samples 64 --family scrub --variant slender
python tools/preview_terrain_shadow_r6.py
```

Requires preserved R3 raw/alpha fields and R5 candidate fields/manifests; the
finisher verifies the input hashes and registered assets. Source root summaries
contain only the last rendered family; individual family manifests are retained
and are the ones the finisher reads. Generated data live in ignored
`work/terrain_shadow_r6/`; final review fields and hashes are under `review/`.
Comparison copies are in Downloads/Byzantine Terrain Shadow R6.

- `earth_rocky_comparison.png`: previous R5 left; revised scatter right, native
  pixel scale. Fewer Rocky stones, more Rocky grass, added Earth stones.
- `grass_finish_comparison.png`: unchanged geometry/coverage, previous R5 left
  and gentler finish right for all three grasses.
- `grass_shape_comparison.png`: native-scale three-column Thin comparison.
- `grass_detail_2x.png`: same256×96 crop in each column, nearest-neighbour2×.
  Left R5, middle finish-only, right slender+finish. No unequal zoom.

All eight preview field alpha/dimension, coverage and provenance checks pass;
comparisons were visually inspected. Original authoring recipes by Astra
(ChatGPT Codex); public original-art licensing remains an owner decision.
External maps retain their verified CC0 licences.

No native tile/edge export, marsh routing, height replacements, bank edits or
installation in this round. Reflected outer field boundaries still need actual
production overscan; mixed terrain joins need review during export. Prior R4
paler retained rocks and grassy marsh proposals remain pending. L-17 stays open.
