# Grass, rocky ground and tree brightness — R6 review

User feedback after the 0.2.3 in-game review, 2026-10-03:

- Thin Scrub's pale grass needs a little more straw-yellow (confirmed explicitly).
- Thick Scrub should be about the brightness of the current thin grass, slightly
  brighter than it. Preserve the distinct dense golden grass shape.
- Rough/rocky ground needs a substantial brightness increase.
- Olives are a tad too dark; Aleppo pines and cypresses are also too dark.
- Use lighting on the actual 3D trees; native 2D art needs color treatment.

**Status: brightness approved by the author on 2026-10-03.** The subsequent
R7 contrast refinement was installed locally in 0.2.4 at 21:34 on 2026-10-03.
Its package retains this rough-ground and olive recipe. See `runtime/READINESS.md` and
`runtime/installed.json` for actual deployment state.
The author then requested more contrast on the 3D trees to reduce the washed-out
appearance. Preserve these grass/rock/olive choices and the approved brightness
reference while testing that separate tree refinement in R7.
Follow-up: rocky ground explicitly confirmed; thin/thick grasses also need mild
desaturation and more contrast. That adjustment is in `../contrast_r7/README.md`.
Original forest_r3 scenes remain intact. Comparison sheets are under ignored
`work/landscape_tone_r6/`; they include locally extracted native pixels.

## Reproduction

```powershell
python tools/preview_landscape_tone_r6.py
& 'C:/Program Files/Blender Foundation/Blender 4.4/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 -t 2 --python art/trees/preview_lighting_r6.py
python tools/compose_landscape_tone_r6.py
```

Blender uses CPU and two threads because other chats are using Blender/GPU. It
opens the saved forest_r3 scenes without their UI or auto-execution, never saves
them, and checks their hashes. No desktop control or game launch.

## Tone recipe

- Thin Scrub: sRGB channel gains R 1.045, G 1.018, B 0.925. Small warm shift;
  mean image luma rises about 2%. Alpha and sprite geometry are identical.
- Thick Scrub: a monotonic, highlight-preserving curve in linear RGB. Its gain
  is solved against all 152 source frames so mean sRGB luma is 1.035 times the
  current pale grass. Shadows and individual blades remain distinguishable.
- Rough earth: same curve, targeting 1.30 times its current mean image luma.
  Source is retained Crusader macro 1497–1648, destination Driven Sand 609–760.
- Olive: source-relative sRGB gains 0.628 / 0.660 / 0.644, approximately 15%
  above the currently installed 0.546 / 0.574 / 0.560. This is still considerably
  darker than the original native artwork. The preview omits game foliage tints.

All 456 adjusted terrain frames are staged for review. Alpha is checked exactly.
`tone_recipe.json` records the numerical curve gains and full-set luma metrics.
These metrics are image measurements, not physical albedo measurements.

## 3D lighting recipe

Materials, texture/albedo graphs, size, geometry, camera, wind pose and colour
management stay fixed. Material input/link hashes are checked. Sun strength rises
from 0.9 to 2.7; world illumination multiplies by 1.5 (1.4 to 2.1). Broad area
fills add 700 W from (7,-9,12), size 9 m, and 350 W from (-7,9,10), size 10 m.
Both face (0,0,4) and remain fixed in world space during camera rotation.

Representative pine and two cypress shapes are rendered at 45/225 degrees,
30-degree elevation, mature wind pose 13, native pixel scale. Comparisons use
the exact render pixels, with no resizing or post-render brightness filter.
`tree_lighting_recipe.json` records scene and material hashes; `checks.json`
records both sides' brightness and silhouette comparisons.

After visual review, use the chosen light recipe in a separate saved scene round
for all six variants and render every age, facing, wind, fall, harvest and helper
state. Do not mix lightened standing sprites with dark lifecycle frames. Existing
forest packaging and verification remain required before an in-game deployment.
The terrain package must then include the reviewed LUTs; adjusted rocky ground
needs private PNGs instead of the existing native texture references. The olive
atlas must retain its original dimensions/UVs for the foliage mask.
