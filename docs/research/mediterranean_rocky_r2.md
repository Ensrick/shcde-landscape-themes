# Rocky R2: irregular stones and shared surface variation

2026-10-06. **PROPOSED**, preview only. Builds on Rocky R1 `3d9d1ee` and
R15 `d6fd152`. No native tile export or installation. Houses remain paused.

## Current direction

Author: "Perhaps 5% grass on rocky and 2% on regular. Make the rocks more
haphazard, vary in size a bit more, and have a unique texture (the texture
part needs to be applied for all of them, grass too) They all look the same.
They should have shapes, shadows, and texture." Follow-up: "For the earth
and rocky also make the some of the grass a bit darker green".

Targets now Earth2%, Rocky5%, Thin30%, Thick60%, Oasis90%. This supersedes
R1's Earth5% and Rocky10%. Common soil maps/4m scale, flat plane, light/camera,
grass size and base palette remain. Extra darker-green clumps apply only to
Earth/Rocky. Revised surface variation applies to grass and stones on **all**
five families. Previous approved and rejected rounds remain unchanged.

## Diagnosis and original geometry

R1 used five shared shapes and maximized nearest-candidate clearance. The
numerically tidy spacing suppressed natural irregularity, and fine mineral
noise on small, very shallow stones lost detail when downsampled. All R1
objects shared the same generated-coordinate noise phase. Colour randomization
alone cannot substitute for readable facets, cast shadows and embedded bases.

R2 original generator: `tools/create_mediterranean_stones_rocky_r2.py`.
48 coherent perturbed icosphere shapes, varied aspect ratios, occasional broad
off-centre cut faces, random per-instance shape/heading/XYZ proportions.
No imported rock model or texture. Shape seed26090680+variant. Placement uses
first valid random candidate, **not** best-spaced candidates:55% around52 random
cluster centres (sigma0.18–0.85m),45% uniform. Periodic16m layout; footprint
clearance uses nominal circular footprints to avoid heavy overlap without
forcing equal spacing or tile margins; it is not an exact mesh-intersection gate.

Rocky has992 pieces:776 small0.035–0.16m,200 medium0.14–0.32m,16 larger
0.32–0.62m. Only16 are in the largest tier. Height caps4.5/7.5/13cm, compressed
and buried according to each shape's actual top. Other grassy families have192
pieces, widths0.045–0.23m, caps3.5/5/6.5cm. This deliberately revises their stone
appearance as requested; it does not falsely claim their old prefix is preserved.
Ground geometry remains exactly flat. Stones/grass/soil are rendered together,
with actual occlusion and common sunlight shadows; masks are diagnostics only.

## Shared original surface recipe

`tools/mediterranean_surface_detail_r2.py`:

- Limestone: four-stop mineral colour ramp, 4D Generated noise at scale4.5
  plus finer scale30. Object Info Random supplies independent phase (x97) and
  value0.72–1.15. Roughness0.72–0.96; coarse/fine bump strengths0.34/0.24,
  distances0.012/0.003m. Facets and mesh relief supply actual shape shadows;
  bump alone cannot change the silhouette or cast silhouette shadows.
- Grass: preserve source UV/alpha/normal/roughness and blade texture luminance,
  then add 4D UV grain scale18/detail2, independent per-clump phase (x113),
  value0.70–1.22 over the inherited green/dry shader. Living-green Earth/Rocky
  clumps have a separate24% seeded darker-green selection; value0.62,
  saturation1.05. Dry clumps are excluded. Original8% dry selection remains.
  This is a 3D shader change, not manually painted sprite recolouring.

Source-derived microdetail is visible in high-resolution crops; subpixel grain
will average at native scale. Judge native shape/contrast/shadows separately.
Do not promise that procedural texture checks prove artistic readability.

All five families use `mediterranean_terrain_lighting_r15.json`:Sun12,
sky1.65/RGB0.84/0.82/0.75, sunEuler40/0/-72deg, angle4deg, Standard/None,
exposure0/gamma1; camera30deg elevation/45deg azimuth. No family-specific
light changes or darkening of soil. Diamond Sharpen0.10 retained.

## Sources, provenance and reproduction

Verified Poly Haven CC0 Dirt/Medium01/Medium02 sources and maps are credited
and registered. Both new original authoring helpers were registered and credited
before use, with SHA-256 and LF checkout rules. The gate now also checks any
registered code asset and fails closed for unregistered surface-detail helpers.
The old unidentified downloaded stones remain unused. Public licensing of
original project art remains undecided.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_rocky_r2.py -- --type earth --samples 64
python tools/preview_mediterranean_rocky_r2.py
```

Requires local verified source packs, original renderer chain, matching R8 scatter
cache/R7 manifest and R15 reference manifests/images. Preserve/transfer these
ignored source-art dependencies with the art workspace; a code-only clone is
not a full source-art package. Each of the five fields gets preflight/final
provenance, input hashes, transforms, material recipe, calibrated grass cover
and holdout stone diagnostics. Thin/Thick/Oasis use the same grass root sequences
and counts as R15; Earth/Rocky use their previous independent patch seeds at
lower density. Stone seeds21/22/23/24; darker-green seed285000+index.

Outputs: `work/mediterranean_rocky_r2/`, per-family source folders with manifests,
and Downloads/**Byzantine Mediterranean Rocky R2**. Native512x256 proofs,
2048x1024 colour/layers, paired source details, five-family board and R1/R2
before/after. Review composition does not alter the colour render.

## Verification and limits

Results are recorded below after the complete render and visual review.
Native mixed-neighbour joins, all macro variants/transitions, slope/height
handling and runtime category routing are not tested by these continuous-field
previews. L-11's installed raised variants remain separate. Author appearance
review, native export/install and in-game acceptance remain pending.

## Complete render results and local review

| Family | Grass cover | Roots | Darker green roots |
|---|---:|---:|---:|
| earth | 1.9742% | 453 | 103 |
| rocky | 5.0034% | 1226 | 265 |
| scrub | 29.9917% | 8998 | 0 |
| thick_scrub | 60.1237% | 23054 | 0 |
| oasis | 90.1248% | 52224 | 0 |

All48 original stone shapes are represented in each stony family. Rocky
isolated stone alpha6.3539%, estimated vegetation occlusion3.5703%; actual
width0.0351–0.6179m, exposed heights0.41–13cm. Regular grassy fields still
contain192 small pieces each, but now use the varied shapes/material/scatter.
Independent soil controls match R15 within1/255, mean below0.000016/255.
Camera/light/flatness/base shader checks pass; Thin/Thick/Oasis selected root
counts and transforms are exact R15. Extra dark living-green clumps occur only
on Earth/Rocky; all five have the grain modifier. Native near-white pixels:
one in Rocky (0.00076%), zero in the other types.

Provenance preflight and all five final manifest gates pass. Separate checks
accept a registered surface helper and reject its missing registration or
changed registry hash. Inspection covers full Earth/Rocky source renders,
paired native/source-detail board, five-family board, grass detail crops and
R1/R2 native before/after. Rocks show more size/shape relief and shaded faces,
with irregular clusters and clear gaps; source blade texture remains readable.
Grass grain is subtle at native scale, clearer in source crops. These are
local observations, not author approval or proof of native tile compatibility.

Final review media: earth_rocky_preview.png, all_terrain_comparison.png,
grass_surface_detail.png and before_after.png. Render completed in about8m;
no game or desktop input. Appearance review remains pending.
