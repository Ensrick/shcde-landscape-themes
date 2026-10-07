# Greek countryside texture and stone review R8 — 2026-10-07

**PROPOSED, not installed. Installed LandscapeThemes0.2.7 remains unchanged.**
Previous preview `8748192` (R7) was too subtle for the author. This round follows:
“I need more variation in color and texture,” “more rocks and stones on the thin
and thick grass,” and “Try to use colors from bright sunny pictures and ensure
the prompt goes for greek countryside.” No houses, trees or runtime edits.

## Sunny Greek reference and AI source maps

The [Argolid countryside photograph](https://commons.wikimedia.org/wiki/File:Rural_landscape_in_the_Argolid_countryside_(50451481806).jpg)
by Julien Seguinot shows exposed pale limestone, warm ochre dust and rusty-brown
earth near green vegetation. Its CC BY-SA2.0 source page was verified2026-10-07;
it was viewed for verbal colour direction only. No photograph was sampled into
maps, passed to image_gen or copied into a released material. Hash/source/licence
records are in `assets_src/terrain_texture_r8/prompts.json` and CREDITS.md. The
separate Freideriki Dionysopoulou olive-grove photo was evaluated and rejected
as too gloomy for this sunny direction; it is not a source of R8 materials.

Built-in `image_gen` edited two project-owned R7 raw texture maps, preserving
each untouched output as `soil_ai_raw.png` and `limestone_ai_raw.png`. Exact
prompts, edit-target hashes and tool mode are in `prompts.json`. The prompts
specify the Greek countryside, Argolid/Peloponnese olive-grove soils, dry dust,
ochre/terracotta/taupe/limestone-grey variation and coarse mineral texture.
They ask for evenly lit albedo despite the sunny palette: the 3D scene supplies
sunshine/shadows. No final render is AI-generated or edited. The generated art
is not a measured PBR set. Public art licensing is undecided; CC0 is not inferred
for these outputs. Reused Poly Haven CC0 source maps remain credited separately.

## Preparation and materials

`tools/prepare_terrain_texture_r8.py` reuses the recorded periodic-plus-smooth
FFT boundary preparation, then produces1024-square, mean-centred linear RGB
colour multipliers. Raw files remain unchanged. Compared with R7:

| Source | Gaussian sigma in source pixels | Target p90 variation | Multiplier bounds |
|---|---:|---:|---:|
| Soil R7 |8|12%|0.80–1.20|
| Soil R8 |0.7|36%|0.44–1.56|
| Limestone R7 |2|18%|0.72–1.28|
| Limestone R8 |1.2|40%|0.38–1.62|

These stronger source maps retain gritty local details that R7 filtered away.
Maps are Non-Color data encoded as half the multiplier; the material doubles it.
Texture wrapping measures are recorded in preparation.json, not presented as
proof that native joins/edge tiles are production-ready.

`tools/terrain_texture_material_r8.py` applies the maps to the actual 3D source
materials. Soil world periods12m/29m with37-degree rotated second sample and15%
blend; original colour multiplied at98% strength. Original diffuse grain,
normal and roughness maps remain. Limestone uses box projection on generated
coordinates with random phase per object,85% multiplier blend and a stronger
warm-brown/cool-grey tint ramp. Per-stone roughness0.48–0.94, specular IOR0.25,
metallic0, original bumps/geometry retained. All five families use this same
recipe and the same physical lights/camera/finishing; no raised ground geometry
or displacement is introduced.

## Added Thin/Thick stones

`tools/append_terrain_stones_r8.py` appends256 roots to Thin (448 total) and448
to Thick (640 total), using existing registered original R2 limestone shapes.
The entire previous192-stone prefix remains in the same locations with the
same transforms. Scatter is deterministic,52% clustered around37 independent
random centres and48% ungrouped. Periodic pre-scale clearance avoids regular
rows and records source separation. Most are low chips with some medium pieces
and occasional larger fragments. Bases are buried; grass geometry occludes
the stones naturally. No translated sprite layer or hand-painted mask is used.
Inherited1.25 geometry scale is applied afterward, as on previous stones.

Earth2%, Rocky10%, Thin25%, Thick55%, Oasis80% grass targets are unchanged.
Earth/Rocky/Oasis stone geometry is unchanged. This is not a new coverage round.

## Reproduction and review

Requires Python/NumPy/Pillow, Blender, registered PBR sources and preserved
R3/R6/R7 source/review checkpoints. Reuse committed raw outputs for exact source
reproduction; regenerating an AI prompt does not guarantee identical pixels.
All new raw/derived assets and five authoring scripts are byte-registered before
use. LF attributes preserve registered hashes in Windows clones. A changed
script/map must have its registry record updated before rendering.

```powershell
python tools/prepare_terrain_texture_r8.py
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r8.py -- --type earth --samples 64 --family earth --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r8.py -- --type earth --samples 64 --family rocky --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r8.py -- --type earth --samples 64 --family scrub --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r8.py -- --type earth --samples 64 --family thick_scrub --variant standard
blender -b --factory-startup --python-exit-code 1 -P tools/render_terrain_texture_r8.py -- --type earth --samples 64 --family oasis --variant standard
python tools/preview_terrain_texture_r8.py
```

The wrapper expands frozen R6/R3 assembly, inserts source materials and stone
additions before render, and preflights registered bytes. Old rounds stay
unchanged. Per-family manifests in `work/terrain_texture_r8/standard_src_<key>/`
are authoritative; the source root summary holds the most recent invocation.
Final fields/comparisons/manifest are in `work/terrain_texture_r8/review/`, with
copies in Downloads/Byzantine Terrain Texture R8. Each field is downsampled once
from2048×1024 to512×256. Comparisons put R7 left and R8 right at the same scale.

Review checks exact grass transforms, exact existing-stone transform prefixes,
unchanged physical lighting, baseline output hashes, new source provenance,
opaque field size, and native coverage alpha. Tiny single-level quantization
differences are recorded; Thin/Thick stone visibility must increase. Final
per-family results and visual verdict are recorded below after rendering.

Source-material review only. Production overscan, tile/edge/elevation export,
native mixed-ground joins, marsh-bank routing and installation remain pending
under L-17. No desktop control or game launch occurs in this workflow.


## Completed offline review

All five source/provenance, grass transforms, old stone-prefix, lighting and
native field checks pass (32 registered art inputs per source manifest).
Earth/Rocky/Thin grass alpha is bit-identical to R7; Thick/Oasis each differ
by one8-bit level in one pixel. Unchanged Earth/Rocky stone alpha is identical;
Oasis stones differ by one level in two pixels. Added Thin/Thick stone alpha
increases as expected and is not described as unchanged.

| Family | Measured grass | Visible stones, R7 → R8 | Mean absolute RGB change vs R7 |
|---|---:|---:|---:|
| earth | 2.076% | 0.220% → 0.220% | 17.41/255 |
| rocky | 9.963% | 5.810% → 5.810% | 14.76/255 |
| scrub | 24.715% | 0.894% → 2.766% | 12.92/255 |
| thick_scrub | 55.027% | 1.476% → 2.964% | 6.87/255 |
| oasis | 79.812% | 1.936% → 1.936% | 2.31/255 |

Both full comparison boards were visually inspected at matching512×256 field
scale. Earth and Thin now show obvious chalky grit, broken ochre/taupe patches
and much stronger source texture detail; Thin/Thick include visible added
fragments within the grass. Oasis has less exposed dirt, so its overall change
is smaller. Earth exposed-soil average remains approximately178/136/108 RGB,
while its p90–p10 luma range increases48.8 to78.6 and fine RMS11.6 to14.9.
This is a stronger texture candidate, not a claim of author approval or correct
native neighbour/elevation rendering. Author preview verdict remains pending.
