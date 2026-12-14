# R7 contrast refinement — 2026-10-03

The author approved R6 brightness, specifically confirmed its rocky ground,
then asked for higher contrast on the 3D trees and somewhat less saturation/more
contrast on the grasses. This candidate preserves R6 as the brightness reference.

**Installed locally in 0.2.4 at 21:34 on 2026-10-03.** All six trees were fully
rerendered and packaged. All 3,552 frames preserve R3 poses/sizes/pivots; six
production lighting comparisons are within 1% of these reviewed previews.
Consult `runtime/installed.json` and `runtime/READINESS.md` for exact installed
hashes and the actual runtime audit result.
The approved R6 rocky ground and olive treatment are preserved without another
adjustment. Full green Oasis was not part of the shown grass comparison; this
pass changes only thin and thick Scrub. Native pixels remain under ignored work/.

## Reproduction

```powershell
python tools/preview_grass_contrast_r7.py
& 'C:/Program Files/Blender Foundation/Blender 4.4/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 -t 2 --python art/trees/preview_lighting_r6.py -- --contrast
python tools/compose_landscape_contrast_r7.py
```

The R6 baseline must exist first; see `../tone_r6/README.md`. Final previews are
in `work/landscape_tone_r7/`. Blender remains headless on two CPU threads, leaving
the desktop and other GPU jobs alone. The original editable scenes are not saved
or modified. Their hashes, material graphs and alpha silhouettes are verified.

## Trees

Increase directional light relative to uniform fill. The first pine probe gave
12–14% more normalized image contrast but was 6% darker. It is retained under
`work/landscape_tone_r7/pilot_lower_fill/`. Brightness compensation repaired that,
but the milder ratio changed front-facing broad-cypress contrast by only 1.1%;
that candidate is preserved under `pilot_mild_contrast/`. The final candidate
uses stronger directional separation, retaining a 1.16 overall brightness factor:

- Sun: 6.38 (approved R6: 2.7).
- World background: 1.7052 (approved R6: 2.1; source scene: 1.4).
- Front area fill: 754 W, diameter 9 m, position (7,-9,12).
- Rear area fill: 116 W, diameter 10 m, position (-7,9,10).
- Both area lights face (0,0,4); all lights remain fixed in world coordinates.
- Material inputs, albedo/texture graph, camera, tone mapping, geometry and wind
  frame remain identical. No sprite contrast filter is used on these trees.

Render representative pine, broad cypress and tall cypress at 45/225 degrees.
The composer requires mean rendered brightness within 5% of R6, an increase in
normalized contrast, and identical alpha. `checks.json` records actual results.
These measurements supplement human visual review; they do not replace it.

Final comparison checks passed for all six views: average brightness remains
within -4.7% to +3.5% of approved R6; normalized luminance contrast rises 5.3–34.4%.
All alpha pixels, scene hashes and material hashes match their references.
The broad cypress has the mildest change from the front and stronger depth from
the reverse angle. Both views are included for human review.

## Grasses

Start with the 304 reviewed R6 thin/thick Scrub PNGs. Saturation multiplier 0.86,
luminance contrast multiplier 1.14, centered on each complete 152-frame family's
mean luminance. In sRGB: `Y + .86*(RGB-Y) + .14*(Y-family_mean_Y)`.

This gives about 14% more image luminance spread while retaining mean brightness
within 0.003%. Original dimensions and alpha remain identical. Per-frame input
and output hashes, means, standard deviations and clipping rates are recorded in
`grass_recipe.json`. Packaging checks those approved output hashes exactly.

## Deployment

`build_forest_r7.py` writes separate six-tree scenes from R3 with unchanged
material graphs. `stage_forest.ps1 -Round forest_r7` rerenders all growth stages,
directions, wind, fall, harvest and helper frames and performs geometry/packing
checks. The full exporter translates and light-links local fills per age so
its four-column layout keeps the single-tree preview illumination.

Package with `package_theme_trees.py --round forest_r7` and
`tools/package_selected_terrain.py --tone approved_r7`. The latter combines this
grass treatment with approved R6 rocky ground and olive colours, retaining exact
alpha and native source geometry. Keep per-map isolation and reversible art.
Installation requires the game closed. A successful preview/export is not proof
of installation; READINESS.md records installed hashes and the actual audit.
