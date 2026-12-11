# Tree sheen and olive tone — review only, 2026-10-03

The author has seen the installed R3 trees in game. Pines/cypresses still look a
little dark; native olives look too bright for the Byzantine region. The author
requested a side-by-side preview before proceeding. **Nothing from this review
has been installed, and no source scene has been changed.** The approved +30%
pine size remains intact.

## Comparisons

- `trees_side_by_side.png`: current R3 materials versus proposed leaf sheen,
  at azimuth 45 degrees. Three representative shapes, rendered at the same size.
- `trees_reverse_side_by_side.png`: the same comparison at azimuth 225 degrees.
  Lights stay fixed in world space; they do not follow the camera.
- `olives_side_by_side.png`: current native olive texture versus the proposed
  darker RGB LUT, using native frames 12, 62 and 112. The original "younger" label
  was incorrect/unverified: the author identified a partly cut tree. Frame numbers
  do not establish the same lifecycle meaning across different tree groups.
  Use `../olive_r5/olive_intact_darker_comparison.png` for the corrected review. Local reference
  only, excluded from Git along with the extracted native pixels.

These are offline render/texture previews, not screenshots. The olive example
does not simulate the game's per-tree foliage tint variants. Alpha, silhouettes,
image dimensions and sprite anchors are preserved; no image resizing is used in
the comparison sheets.

## Reproduce

From the repository root, use the existing Blender 4.4 binary, with no desktop UI:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 -t 2 --python art/trees/preview_foliage_r4.py -- --stronger
& 'C:\Users\danjo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' art/trees/research/preview_olive_lut.py
& 'C:\Users\danjo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' art/trees/compose_foliage_r4.py --stronger
```

Tree recipe: live-leaf roughness 0.16–0.32 (textured), specular level 0.70, coat
weight 0.35, coat roughness 0.17. Main sun energy 3.6 instead of 0.9; a broad
700 W / 9 m area fill faces the crown from (7, -9, 12). Base color, bark materials,
world lighting, camera, geometry, scale and pose are preserved. The extra lights
also affect bark illumination naturally. Exact inputs/source hashes are in
`render_recipe.json`. The earlier softer attempt remains in `../foliage_r4`.

Olive recipe: per-channel 8-bit sRGB LUT `round(channel * gain)` with gains
R=0.78, G=0.82, B=0.80. This tones down both the pale branches and yellow foliage,
while retaining their relative highlights and texture. Alpha is copied exactly.
Native frame records are in `../foliage_r4/olive_recipe.json`.

## Next step after visual review

Keep this pending until the author chooses the treatment. A full forest render
would then apply the approved light/material recipe to every state and view.
An olive implementation must affect **Byzantine maps only**, cover all native
growth/wind/fall/harvest states, and restore the native sprites/materials in
Desert. Inspect the native Foliage shader/mask and preserve its variant colors
before deciding the exact runtime filter. Do not mutate shared sprite arrays,
foliage color tables or original game textures globally.
