# Bare Dirt Earth R2 — remove the visible tile repeat

State: **PROPOSED**, preview only, not installed. Houses remain paused.
This supersedes the rejected R1 appearance, while preserving it as reference.

Author verdict, 2026-10-05: "This looks terrible. It's like repeating tiles."

## What went wrong

R1 explicitly mapped the photograph once per one-metre game tile. Integer
sample origins made its boundary phase match, but repeated the same dark/light
soil landmarks on every diamond. Cropping a continuous master does not remove
a repeat already built into the shader. Its opaque-alpha tests never measured
this failure. The rejected material's one-tile detail correlation is 0.965
in both tile directions.

Do not return to one photograph per tile to solve joins. Do not use a clean
continuous patch as the only evidence that independently selected game tiles
will look right.

## Corrected material procedure

Source remains the author's `dirt_4k.blend.zip`, extracted under ignored
`assets_src/dirt_4k/`. Poly Haven Dirt by Charlotte Baglioni, CC0; licence and
source hashes are recorded in CREDITS.md and the R1 research note. Source blend
and all downloaded texture files are unchanged.

1. Append the human-authored material to resolve its diffuse, normal and
   roughness maps. Use those maps, not generated replacement dirt.
2. Condition albedo **in the Blender material input**, before rendering. Byte
   image pixels are decoded from sRGB to scene-linear. Subtract a periodic
   Gaussian low-pass (sigma 180 source pixels) from the 4K photograph, then
   restore its original linear mean, with grain gain 1.35. This removes broad
   photographic brown/light patches while retaining photographed grain. It
   does not change ground shape, and it is not a per-sprite correction.
3. Sample at 2.4 m with three offsets, orientations 0/37/-53 degrees and relative
   periods 1/1.157/0.883. Mix the first two smoothly using world noise
   (scale 0.8, detail 2; factor 0.2–0.8); mix the third at 0.3. Native patches
   use different deterministic offsets. Their soil-colour distribution and
   detail density remain the same.
4. Roughness uses the same samples and weights. Rotate sampled normal vectors
   back into world axes before mixing; world normal strength 0.3. Keep
   specular IOR level 0.18 and no displacement.
5. Render flat continuous patches for each of 36 singles and four patterns
   each of 2x2, 3x3 and 4x4. Include ground overscan: every eventual native
   ground pixel must have opaque soil behind it before filtering. No domes,
   grass, edge bands, tile rims or per-tile shading.
6. Retain established terrain camera and lighting: orthographic 30-degree
   elevation, 45-degree orientation, 2:1 projection, 4x supersampling, Cycles
   32 samples, Standard view. Sun 1.8, Euler X40/Z-72; world strength 1.65,
   linear colour 0.78/0.75/0.68. Sun-soaked appearance remains from lighting.
7. Downsample each whole patch once, then crop native 64x32 pieces in draw
   order (row+column, then row). Enforce the complete flat native diamond;
   pivot 0.5,16.5/32. No per-tile resampling or edge colour repainting.

The derived float albedo hash, source/input hashes, source mean, sampling and
lighting are recorded in `work/dirt_earth_r2/render_manifest.json`.

## Rejected local probes

Preserved under `work/dirt_earth_r2/`:

- `rejected_edge_band/`: a common finer-grained border around each patch
  created a visible diamond outline. Its density differed from the interior;
  join/interior RGB-gradient ratios were 1.79–1.87. Do not repeat this fix.
- `rejected_colour_space/`: treating encoded byte-image colour as linear
  made albedo too pale. Explicit sRGB decoding repaired it before review.

## Reproduction and review

Run headlessly from the landscape repository:

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_dirt_earth_r2.py -- --type earth --samples 32
python tools/finish_dirt_earth_r2.py
```

No game path is needed; no installed file is read or modified by R2. Original
installed Earth remains frozen under `work/dirt_earth_r1/reference/`.

The renderer also makes 16x16 continuous proofs at 1.2 m and 2.4 m for
inspection; the selected export uses 2.4 m. The finisher independently packs
16x16 fields of randomly chosen macro patches, mixed patch sizes and singles.
Selection seed 52731 and full sprite-ID layouts are saved. The review board
shows R1 beside two new 8x8 fields at native size and a 2x nearest-neighbour
detail enlargement. Native 16x16 fields and 2x enlargements are retained.

Local checks in `checks.json`:

- 152 flat pieces with fully opaque native ground, transparent outside it.
- All 48 patch reconstructions recover their displayed source RGB exactly,
  maximum error zero, including overlapping diamond pixels.
- Patch-join/interior RGB difference ratios: macro 1.062; mixed 1.092;
  singles 1.101. The rejected band treatment was about 1.8.
- One-tile detail correlations: mixed 0.014/0.006; singles 0.056/0.026;
  rejected R1 0.965/0.965. Measured after subtracting a four-pixel low-pass
  and excluding the field boundary. Current regression gate: correlation
  below 0.3 and join ratio below 1.25. These are checks for this local defect,
  not universal art-quality or in-game acceptance criteria.

The final continuous, shuffled-single and comparison images were inspected.
The R1 repeating landmarks and the failed edge-band grid are absent from the
new preview. Grain, colour and brightness still require the author's review.

Review: `work/dirt_earth_r2/dirt_earth_r2_review.png`; also copied to Downloads
under `Byzantine Bare Dirt Earth R2`. Nothing installed. Thin/Thick Scrub,
Oasis, rocks, trees and houses are unchanged. Native brush/shade routing,
neighbouring-terrain transitions and in-game acceptance remain separate checks
before deployment; do not describe this preview as game-ready acceptance.
