# Bare soil R5 — stronger sunny brightness

State: **PROPOSED** package; author-approved bare-soil material appearance only.
Author, 2026-10-06: "Excellent." Approval refers to R5 candidate
`1a2881d57092a9020414f85222ba4332e89955b4`, with evidence in
`work/dirt_sunny_r5/`. No native export, installation or in-game acceptance.

Author,2026-10-06: "Looks sharp, not sunny enough and bright enough."
This confirms the R4 sharpening direction, not acceptance of its appearance
or of the complete tileset. R4 is retained untouched as the before image.

Lighting changes only: sun2.6 ->5.0; world1.45 ->1.65; world linear colour
0.78/0.77/0.72 ->0.84/0.82/0.75. Sun angle/direction, exposure, material
saturation/value/roughness/specular, original albedo/normal maps, 4m texture
period, source sample phase, flat geometry, camera, resolution and Diamond
Sharpen0.10 stay exactly as R4. No high-pass albedo or extra texture averaging.

`tools/render_dirt_sunny_r5.py` applies checked literal substitutions to the
frozen R4 renderer; its own hash and inherited input hashes are recorded.
`tools/preview_dirt_sunny_r5.py` reuses the R4 comparison recipe with R4 as
the before frame. Run headlessly:

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_dirt_sunny_r5.py -- --type earth --samples 64
python tools/preview_dirt_sunny_r5.py
```

Inspected matching render close-ups and the full2048x1024 image. Native
equivalent mean luminance120.07 ->143.20 (+19.3%). Adjacent-pixel luminance
differences rise3.56 ->4.36 because of brighter lighting; the sharpening
factor did not change. No native channels clip.1181/2,097,152 high-resolution
pixels (0.056%) have a clipped channel, chiefly isolated bright grains.
The comparison retains visible grains and local shadows; these measurements
do not establish author acceptance or prove all future terrain blends work.

Evidence: ignored `work/dirt_sunny_r5/`, sunny_raw.png, sunny_sharp.png,
sunny_before_after.png, sunny_closeup.png, native proof, manifest.json and
checks.json. Downloads copy: `Byzantine Dirt Sunny R5`. No source texture,
installed terrain, tree, house, runtime or game file changed. Unified-soil
workflow remains in ../PBR_GROUND_WORKFLOW.md. Brightness review is approved;
grass palette/density choices are still under discussion, and
all native tile/transition export checks remain pending.
