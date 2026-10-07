# Terrain texture readability diagnosis — 2026-10-06

State **PROPOSED**, diagnostic only, not an art approval. Source art and installed
game unchanged. Author reports softness relative to vanilla terrain and asks
whether lighting, shadows, sharpening or image/colour curves can identify the
missing qualities. Reference current Rocky R2 `e0e6f94`.

## Measured comparison

`tools/analyze_terrain_readability_r1.py` assembles four existing native4x4 macro
patterns at actual64x32 tile scale, using extracted dimensions/pivots and the
documented piece order. Reference bases305/153/761/1193/457:Earth, Earth+Stones,
Thin, Thick, Oasis. Compare192x96 fully covered centre crops with Rocky R2
native512x256 fields at the same physical pixel scale. Colours are unmodified
extracted game PNGs. Native alpha encoding residuals251–254 are permitted;
real transparent borders are excluded. No native pixels go into the mod.

Reference material and feature density differ; this is a style/texture diagnostic,
not an image-difference score or proof of equivalent content. Runtime tint/light
is not simulated. Scale bands are Gaussian high/band-pass RMS, not a formal
Fourier spectrum. Mean-brightness normalization is multiplicative without clipping
for statistics, not a rendered candidate. Each script/input/reference image hash
is recorded in ignored analysis.json.

| Family | Stock fine RMS | R2 fine RMS, brightness normalized | Stock middle RMS | R2 middle RMS, normalized |
|---|---:|---:|---:|---:|
| Earth | 18.31 | 3.58 | 13.36 | 3.19 |
| Rocky | 22.74 | 4.95 | 18.45 | 5.20 |
| Thin | 20.89 | 5.25 | 16.03 | 6.81 |
| Thick | 17.67 | 4.92 | 12.86 | 6.22 |
| Oasis | 14.52 | 3.99 | 10.27 | 3.97 |

Fine:original minus Gaussian sigma0.7px. Middle:blur0.7 minus blur2px.
Broad:blur2 minus blur5px. Stock fine contrast is3.6–5.1 times higher in these
samples. Earth p90-p10 luminance span78.20 versus23.33 in R2; Rocky111.02
versus28.77. These spans are unnormalized. R2 has narrow soil value variation
and much weaker tiny detail, even when different overall brightness is accounted
for. These observations support the author's softness report.

Grass isolated alpha after whole-field native downsampling also reveals mixed
coverage. Thin:4.67% of field pixels alpha>0.9,58.06% between0.1 and0.9.
Thick:18.66% solid,75.21% mixed. This concerns blade silhouettes/antialiasing,
not final ground transparency (final soil is opaque). Many fine blades average
with soil during reduction; this plausibly contributes to softness. It does not
prove widening all grass geometry is the right artistic correction.

## Local pipeline evidence

- R2 proof uses2048x1024→512x256 Lanczos, a single4x reduction.
- Diamond Sharpen0.10 is applied before reduction; there is no final native-pixel
  sharpening in the R2 preview script. Its sampling scale differs from the old
  `finish_frames.py` sigma0.9/gain0.6 native unsharp finish.
- Cycles denoising is explicitly disabled in render_ground.py; do not blame
  a denoiser for this evidence. There is no saved pixel-filter-width inventory
  in R2, so its actual film filter is unverified rather than asserted default.
- Current source has Sun12, sky1.65, sun angle4deg, Standard/None. Increasing
  light intensity alone has not been tested as a texture fix. Contact shadows,
  normal detail and feature scale are separate from brightness.
- Native Earth reference contains strong crack/aggregate shapes; current Dirt
  PBR uses finer photographic detail at4m period. More source resolution or more
  random variants cannot alone guarantee readable pixels after reduction.

## Finishing-only experiment and inspection

Same current native crops, no new noise, no colour palette or alpha edits:

1. Moderate: luminance unsharp sigma0.65/gain0.65, local detail sigma3/gain0.30.
2. Strong: sigma0.65/gain1.0, local detail sigma3/gain0.60.

Subtract a0.8px-value dead zone, ramp to full sharpening at2.4; suppress tiny
fluctuations. Add luminance detail equally to RGB, leaving chroma differences
until clipping. These are exploratory crops, **not** an approved export recipe.
Moderate clips any RGB channel in0.04–0.77% of sample pixels. Strong is visibly
crisper but risks bright fringes/speckling. Statistics and inspected board show
that finishing improves readability without reaching stock detail strength.

Inspected native comparison and texture-band curves. Stock terrain has strong
multi-pixel grain and darker creases. R2 looks smoother and finer; moderate
finishing improves edge definition, strong can look crunchy. Do not use an
arbitrary histogram match or amplify until RMS scores agree: that could flatten
approved colour, generate halos and turn sampling noise into artificial texture.

## Next focused experiments — proposals, not implemented corrections

1. Source-feature scale: bare soil4/6/8m material-period comparison at identical
   camera/light/native pixels; larger period enlarges source features. Preserve
   the flat ground plane; no domed tiles. Test stronger normal-map relief
   separately after selecting a readable scale.
2. Light separation: test lower sky fill and smaller sun angle while retaining
   sunny warmth/mean brightness. Compare identical saved scene content, not
   randomly rescattered fields. A smaller angular source should give firmer
   shadow edges; treat its visual benefit as untested locally.
3. Native finish: compare current, moderate and edge-limited variants on a whole
   overscanned patch after **one** downsample, then cut tiles. Use one common
   recipe across ground families, test black/white clipping, chroma shifts,
   halos and independent mixed-neighbour seams. Do not sharpen tiles separately.
4. Grass: inspect blade width/solid-pixel mass at native size before changing
   geometry. A selective3D thickness/texture-alpha experiment could help fine
   features survive without globally enlarging previously approved clumps.

## Primary technical references

- [Blender Cycles Film / pixel filtering](https://docs.blender.org/manual/id/4.0/render/cycles/render_settings/film.html): smaller filter width preserves crispness, larger widths soften and reduce aliasing. No local filter-width diagnosis yet.
- [Blender SunLight angular diameter](https://docs.blender.org/api/4.2/bpy.types.SunLight.html): sun angle is the source's angular diameter; not its energy.
- [Blender colour-management views](https://docs.blender.org/manual/en/5.0/render/color_management/displays_views.html): colour transform/highlight handling is distinct from lighting and feature scale. We already use Standard; an AgX explanation does not fit this pipeline.

```text
python tools/analyze_terrain_readability_r1.py
```

Needs existing local extracted native sprites/inventory and Rocky R2 review
files. Outputs ignored work/terrain_readability_r1 and Downloads/**Byzantine
Terrain Detail Diagnosis R1**:native_detail_comparison.png,
texture_frequency_curves.png and analysis.json. No install, game launch,
desktop input, source material/geometry changes or author appearance acceptance.
