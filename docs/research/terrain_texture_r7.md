# AI-assisted terrain source textures R7 — 2026-10-07

**PROPOSED, review only; installed landscape 0.2.7 is unchanged.** Baseline
`a124082` is the R6 gentler finish and revised Earth/Rocky scatter. The author
said "Good good", then requested a subtle splash of natural colour under all
ground types: lighter/darker patches, brown/grey stone marbling, and some
variation in stone shine/roughness. They explicitly requested generative AI
for source textures, not finished renders. This round follows that distinction.

## Sources, provenance and preparation

The built-in `image_gen` tool produced two preserved source maps:

- `assets_src/terrain_texture_r7/soil_ai_raw.png`: edit of the registered Poly
  Haven Dirt diffuse map, `assets_src/dirt_4k/textures/dirt_diff_4k.jpg` (CC0).
  Requests subtle brown/ochre/grey variation while retaining fine soil grain.
- `assets_src/terrain_texture_r7/limestone_ai_raw.png`: new generated unlit
  limestone albedo, no image reference. Restrained sandy ivory, beige and warm
  grey, with small brown/taupe and cool-grey mineral markings.

The complete prompts and tool mode are in that folder's `prompts.json`.
Untouched outputs are kept beside derived maps, not overwritten. No Firefly
sprite or final terrain render was input to image generation. Generation did
not supply measured normal/roughness maps; these are art-directed colour
sources. Generated source provenance is recorded, not asserted to be CC0.
Public licensing of original AI-assisted project art remains the owner's choice.

`tools/prepare_terrain_texture_r7.py` creates 1024×1024 colour multipliers,
rather than replacing the original4K PBR textures with lower-resolution AI art:

1. Convert source colour to linear RGB; retain raw source files unchanged.
2. Use periodic-plus-smooth FFT decomposition to remove the smooth wrap-edge
   mismatch, without copying a repeated edge strip or mirroring large motifs.
3. Apply periodic Gaussian sampling for the variation layer: sigma8 source
   pixels on soil,2 on limestone. This does not filter the original PBR grain.
4. Normalize each colour channel's mean to a neutral multiplier1.0. Soil has
   target90th-percentile variation12%, capped20%; limestone18%, capped28%.
5. Store Non-Color data as `0.5 * multiplier`. The shader doubles that value.

`preparation.json` records raw/derived hashes and parameters. Mean channel
multipliers are within0.00011 of1.0. Mean encoded wrap-edge changes are about
0.37/255 on soil and2.20/255 on limestone. These are texture sampling measures,
not proof of finished native-tile joins. All raw/derived maps and authoring
recipes are registered in `docs/assets/landscape_assets.json` before rendering,
with a corresponding CREDITS.md entry. The new small source package is committed
explicitly despite the general imported-source ignore rule, so a clone retains
the actual generated maps and prompts. Other downloaded sources remain local.

## Material settings

`tools/terrain_texture_material_r7.py` changes only the 3D materials:

- Soil retains the original diffuse grain, normals and roughness. AI-derived
  variation is sampled in world coordinates at8m and17m, with the second
  sample rotated37 degrees and blended35%. Multiply into the existing soil
  colour at80% strength. The average palette stays near the liked R5/R6 soil.
- Stones retain the original48 meshes, burial, placement, normals and procedural
  mineral grain. Sample the limestone variation using box projection with
  independent per-object phase, then multiply at85% strength. A restrained
  individual tint ramp gives some stones warmer brown and others cooler grey.
- Stone roughness varies independently per object from0.48 to0.94. Specular IOR
  level becomes0.25, metallic stays0. They remain natural stones; no painted
  white glare, metallic shader or altered geometry is introduced.

All families use the same material recipe. Grass shading and geometry are
unchanged. Standard R6 is the baseline, not its optional taller/narrower Thin
trial: Earth2%, Rocky10%, Thin25%, Thick55%, Oasis80%, with the existing1.25
geometry scale. Source sunlight, camera, finishing recipe and soil hue are kept.

## Reproduction and review

First prepare the recorded maps, with Python/NumPy/Pillow:

```powershell
python tools/prepare_terrain_texture_r7.py
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r7.py -- --type earth --samples 64 --family earth --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r7.py -- --type earth --samples 64 --family rocky --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r7.py -- --type earth --samples 64 --family scrub --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r7.py -- --type earth --samples 64 --family thick_scrub --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r7.py -- --type earth --samples 64 --family oasis --variant standard
python tools/preview_terrain_texture_r7.py
```

Requires the registered PBR sources and preserved R3/R6 review fields. Reuse the
committed raw AI maps for exact output; rerunning a generation prompt does not
guarantee identical pixels. Do not regenerate registered maps or code without
updating their byte records and recording a new round. The renderer assembles
the frozen R6/R3 scene, inserts material edits before rendering, and includes
the new source hashes in its provenance preflight. The inherited scene layers
are not edited in place. R7 individual family manifests are authoritative;
the source root summary contains only the most recently rendered family.

Ignored outputs: `work/terrain_texture_r7/standard_src_<family>/`, source copies
under `standard_src/`, final native fields/comparisons/manifest under `review/`.
Downloads/Byzantine Terrain Texture R7 contains comparison copies and raw maps.
Comparisons show previous R6 left, source-texture variation right, both at
512×256 native field scale. Native final fields come from Blender, not image_gen.

The finisher checks exact grass/stone transform records, unchanged lighting,
preserved R6 baseline hashes and registered art inputs. Native coverage alpha
is bit-identical for Earth/Rocky/Thin and Thick grass. Thick/Oasis stone alpha
differs by one8-bit level in two pixels each; Oasis grass differs by one level
in one pixel. All other coverage pixels match. The gate records these small
quantization differences, permits at most one level in three pixels per pass,
and does not describe them as bit-identical. It applies the unchanged R6
finishing pass after one downsample. In the
Rocky probe, average exposed soil RGB stays approximately175/133/105. Average
absolute whole-field RGB changes are about3 levels;90% of channel changes are
at most6–7 levels. A few highlight/stone changes are larger. This is deliberately
subtle variation, rather than a new overall hue or exposure.

The source maps are unlit art-directed textures, not a physically measured PBR
set. Production overscan, native tile/edge export and mixed-ground seam testing
remain pending. No game launch, terrain installation, object/house/tree edits or
changed native banks/marsh/water/pitch/beach in this round. Prior edge/height
work is still tracked under L-17; a source-material preview does not close it.

All five final source/provenance, transform, lighting and native-precision
coverage checks pass. Both Earth/Rocky and all-grass comparison boards were
visually inspected before sharing. This is one restrained texture attempt,
not an author-approved final material or a native terrain export.
