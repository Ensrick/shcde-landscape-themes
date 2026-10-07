# R14: small embedded pebbles and independent scatters

2026-10-06, PROPOSED preview. No native export/install. Reference R13 `b47400e`.

Author: "Those rocks are way too big. The grass should naturally obscure them,
they shouldn't look like they are up a layer in photoshop or something.
It's unnatural." Then: "Try not to use the exact same layout for each grass."

## Scope and source

Use a new original generator `tools/create_mediterranean_stones_r14.py`, keeping
R13's source and review media intact. Register its byte hash, derivation and
authorship in the ground asset inventory before use. No downloaded stone source.
The provenance gate now recognizes every version of the original stone generator,
instead of recognizing only the first filename; all require registration.

Reduce widths from 0.18–0.40 m to 0.08–0.18 m (about 45% of prior width),
compress vertical scale to 70%, and bury the base by 0.20 of width instead
of 0.065. Keep 64 roots, angular geometry and the same limestone shader.
Each stone is in the same Cycles scene as soil/grass, so lighting, shadows,
depth intersection and vegetation occlusion are computed together.
No stone pixels are pasted over a grass render.

Independent seeds: Thin 26090621, Thick 26090622, Oasis 26090623. Each has
its own root coordinates, sizes/rotations and seeded five-shape set. No tile
inset or grid alignment. Keep the previously approved grass scatter/transforms,
blade size, 30/60/90% cover, materials and shared Sun8 lighting unchanged.
Earth remains without extra stones. This correction separates the **stone**
layouts, rather than changing the approved grass grouping at the same time.

## Render and review

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r14.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r14.py
python tools/check_asset_provenance.py --manifest work/mediterranean_grass_r14/manifest.json
```

Uses the preserved R8/R11 scatter inputs and R12/R13 shared renderer, as documented
in R13. Outputs in ignored `work/mediterranean_grass_r14*/`, with current previews
copied to Downloads/Byzantine Mediterranean Grass R14. The comparison has R13
on the left and R14 on the right; the main board shows current native/source views.

After each colour render, render two diagnostic layers: visible stones with
grass and soil as holdouts, then the same stones without grass and with soil
still a holdout. This exposes real foreground vegetation/depth coverage.
The finisher can leave faint holdout alpha outside stone silhouettes, so estimate
visibility only within isolated-stone alpha >64/255 and bound visible alpha by
isolated alpha. Do not count outside holdout/filter residuals as stones. These
diagnostics measure the scene; they are never used to assemble the final art.

Checks verify exact grass transforms/materials/camera and shared lighting;
grass alpha targets; Earth pixels within 1/255 render quantization; independent stone seeds;
registered inputs; positive exposed stone height below 5 cm; partial grass
occlusion in all families, increasing substantially in Oasis relative to Thin.
Checks and review images complement author judgement; technical gates alone
do not certify a natural appearance or native game tile joins.

## Results and inspection

Final render completed in about197 seconds. All input/provenance, grass layout,
material/camera/light, independent seeds and alpha target checks pass. Stone
exposed heights range0.86–3.72cm. Isolated stone cover0.23% Thin,0.30% Thick,
0.24% Oasis. Estimated grass occlusion within robust isolated footprints is
27.0%,57.9%,87.1%, respectively. Independent soil controls agree within1/255,
mean0.0000105/255; Earth agrees with R13 within1/255, mean0.0000101/255.
Near-white native pixels remain zero; grass cover remains29.99/60.12/90.12%.

Inspected native/source board, four-family R13/R14 comparison and the Thin
holdout layer. Pebbles now read as small surface fragments, with most obscured
in Oasis. They are much less prominent than R13; artistic balance still awaits
review. Actual 3D render supplies all occlusion; diagnostic masks never alter
final art. Earlier sources/review media remain. No native export/install.

## Author review, 2026-10-06

"That's good, don't remove from this, but add more of varying sizes."
Approves R14's small embedded pebble treatment and protects existing stones;
new additions are R15. Later direction asks brighter sunlight, so lighting is
revised separately across all families. This is preview appearance approval,
not native export or in-game acceptance. Baseline `aa0139a` remains preserved.
