# Short, sparse custom grass — first review, 2026-10-04

State: **PROPOSED**, not installed or accepted. Baseline code commit: `5d1b705`.

The author's direction: “What I wanted is for all tiles to have spotty grass,
but shorter, and more sparse coverage.” The reported defect is some tiles
appearing completely grassy beside tiles with no grass. Which brush exhibits
the worst defect is not yet confirmed; custom Earth was the stated first probe.
Do not claim this preview fixes all terrain families or the reported in-game bug.

## Actual work and evidence

`tools/custom_grass_sparse_r1.py` loads the existing renderer definitions without
rewriting or executing its normal output path. It modifies the 3D scatter recipe
and renders to ignored `work/custom_grass_sparse_r1/`. No sprite-mask thinning or
image generation is used. `tools/finish_custom_grass_review.py` redirects the
existing finisher to the same isolated folder, reads the installed 0.2.6 Earth
frames for comparison, and makes a Downloads review copy. It does not write to
the staged theme, native files, installed plugin, or the old source renders.

- Full custom Earth family: GM55 IDs 305–456, **152 finished frames**.
- **527 tufts**, three or four per tile, stratified and jittered by quadrant.
- Small/medium Poly Haven Grass Medium 01 meshes; XY scale 1.10–1.35,
  vertical scale multiplier 0.50–0.62, approximately **2.17–4.47 native pixels tall**.
- No tuft is flattened differently just to fit one frame. A root shifts slightly
  away from the back edge if its whole bounding box would otherwise be cropped.
- Raised single frames use dome factor 0.08, reducing the large bare mound effect.
- Dry amount 0.60 and value 2.2 keep a muted grass contribution visible against
  the soil; material hue/saturation and all parameters are in `recipe.json`.
- Separate grass-only transparent renders measure native-scale contribution:
  **0.287–3.694%**, mean **1.955%**, of ground-diamond area, weighted by alpha.
  Every frame has nonzero visible grass, with a threshold of 16/255. This is a
  narrow rendering measurement, not proof that every tuft is readable in game.
- All native widths, heights and bottom pivots retained; ground diamonds opaque.

`prototype_inventory.json`, `recipe.json`, `checks.json`, the complete PNGs,
render logs and `comparison.png` are in the ignored round folder. The comparison
assembles four distinct 4×4 macro groups into an 8×8 field, then shows four
representative single frames at 3× nearest-neighbour scale. It is an offline
comparison, not a screenshot or simulated in-game terrain lighting.

The first probe with tiny meshes and vertical multiplier 0.30–0.42 was rejected
locally: some frames had effectively no readable native-scale grass. The current
recipe uses larger-footprint clumps while retaining shorter blades. Rendering a
grass-only pass exposes this failure instead of assuming object counts prove it.

## Run and reproduce

Use the repository's configured Python (Pillow and NumPy) and Blender 5.2.
Run Blender headlessly at below-normal priority, with its stdout/stderr redirected
to the round folder; never launch the game or control the desktop.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/custom_grass_sparse_r1.py -- --type earth --samples 24 --ss 4
python tools/finish_custom_grass_review.py
```

`--diagnose` inventories prototype meshes only. `--only` can limit a diagnostic
render, but all 152 frames are required for a complete family review. The finisher
does not stage or install any frames. Source hashes are captured in the round.

## Sources and remaining work

Existing source models/materials identified through their Blender names and
texture paths, with hashes in CREDITS.md:

- [Grass Medium 01](https://polyhaven.com/a/grass_medium_01), Rico Cilliers and Rob Tuytel.
- [Grass Medium 02](https://polyhaven.com/a/grass_medium_02), Rico Cilliers; inventoried source list, not selected for the final recipe.
- [Withered Grass](https://polyhaven.com/a/withered_grass), Charlotte Baglioni.

Official pages and [Poly Haven's licence](https://polyhaven.com/license) identify
these as CC0. Checked 2026-10-04; local source SHA-256 values are recorded. The
asset API rejected the attempted checksum query with HTTP 403, so no remote
checksum match is claimed. No source downloads or pixels are committed.

Still open: author visual review; confirm the affected brush; Earth-and-Stones
source provenance and matching scatter; dense imported Thin/Thick Scrub if those
are the reported problem; transition/shade comparisons in all four map rotations;
actual saved-map tile selection and in-game acceptance. Do not install this
preview or overwrite reviewed grass/rock/forest/house art without the next
authorized staging and installation step.
