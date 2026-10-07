# R15: append mixed-size pebbles and stronger shared sunlight

2026-10-06. PROPOSED preview; no native tile export or install.
Reference R14 `aa0139a`, whose pebble integration the author approved:
"That's good, don't remove from this, but add more of varying sizes."
Then: "Also, make it brighter, these look like a cloudy day in the mediterranean."
The first approval protects the existing pebble geometry/placement; it does not
freeze illumination against the later brightness instruction.

## Protected prefix and additions

Original `tools/create_mediterranean_stones_r15.py` calls the unchanged original
R14 generator, then appends new objects sharing its meshes and procedural material.
Each family's first64 records, matrices, shapes and materials remain exact R14.
Keep independent family seeds26090621/22/23. New scatter uses that seed+15000.
All sources/hashes are registered before rendering; no unidentified stone import.

Add128 per family:64 small (width0.045–0.085m),48 medium (0.085–0.15m),
16 slightly larger (0.15–0.23m). Shuffle categories deterministically; roots
alternate uniform candidates with every third addition near an original pebble.
Use periodic clearance against existing bounding footprints, preventing a new
object from covering an approved pebble. Every original object remains, rather
than resampling a denser field from scratch. Total192 roots per16m field.

Use R14's70% vertical scale and at least0.20-width burial. Added objects are
buried deeper where necessary to cap exposed height at3.5cm; the original
prefix retains its exact heights (up to3.72cm). No global flattening, movement,
resizing or deleting of approved geometry. Rendering together with grass/soil
provides foreground vegetation occlusion and shared shadows.

## Common sunlight

One `tools/mediterranean_terrain_lighting_r15.json` applies to Earth, Thin,
Thick and Oasis. Sun energy8→12; sky strength1.65, warm sky colour, light
direction/angle, Standard colour management/exposure, camera and finishing
stay unchanged. Grass shaders, sizes, positions, dry selection and30/60/90%
coverage stay unchanged. Soil shader/maps/scale stay unchanged. Rocky/future
terrain families must use this preset too; this round renders four current
families, not a new rocky atlas. A prior Earth-image equality check is intentionally
replaced by a common-light check because the author requested brighter Earth too.

## Reproduce and review

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r15.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r15.py
python tools/check_asset_provenance.py --manifest work/mediterranean_grass_r15/manifest.json
```

Restore registered ground packs and preserved R8/R11/R14 manifests/cache before
running, following prior round docs. Preflight covers both original stone
generators and actual source maps. The final manifest asserts exact approved
prefix records and hashes the R14 reference manifest. Full source/native previews,
holdout visibility diagnostics, comparisons, manifests/checks and changes.md go
to ignored `work/mediterranean_grass_r15*/` and Downloads/Byzantine Mediterranean
Grass R15. Comparison shows R14 left, R15 right. No diagnostic mask is pasted
into final colour renders.

Verification covers the preserved64-stone prefix per family,192 total with
exact size-category counts, unchanged grass transforms/shaders/camera/cover,
shared sunlight, actual source hashes/provenance, near-white clipping and
vegetation occlusion using R14's robust-footprint holdout measurement. Native
tile joins/transitions and game acceptance remain separate work.

## Results and visual review

Final Cycles render completed in about217 seconds. All64 prefix records per
family are exact R14, including original size/position/matrix/material. Totals192,
with128 additions and exact64/48/16 size-category counts. Grass transform/shader,
camera, alpha targets and source/provenance checks pass. Mean native luminance:
Earth159.21→178.58, Thin141.75→158.51, Thick126.17→140.46, Oasis114.30→126.89.
This is an11–12% whole-field lift, including new stones, not a matched-grass
measurement. Near-white native fraction is zero for all types. Independent soil
controls agree within1/255, mean difference0.0000110/255.

Grass cover remains29.99/60.12/90.12%. Stone isolated cover0.606/0.583/0.574%;
estimated grass occlusion in the robust footprint28.8/62.5/88.2%. Total exposed
stone heights0.46–3.72cm, including the preserved originals. Inspected native/source
board, native R14/R15 comparison and initial Thin closeup. Added stones provide
more fragments and varied sizes; they stay low and most are obscured in Oasis.
Illumination looks warmer/brighter locally, preserving readable ground and grass
detail; sunlight/addition review remains pending. Native export/install unchanged.

## Author appearance review, 2026-10-06

Author: "Grand, let's make the rocky terrain now". R15 sunlight and grassy
terrain preview appearance approved (d6fd152); native export, transitions and
game acceptance remain pending. New Rocky10% and Earth5% are separate
[Rocky R1](mediterranean_rocky_r1.md) previews; preserve this reference.
