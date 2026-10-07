# Grass R10: intermediate distribution, 2026-10-06

State: PROPOSED preview; no native tile export or installation.
References: even-spread R8 `33183fb` and patchier R9 `f19e606`, both preserved.

Author: "I want something between loose patches a and more spread".
Change only Thin/Thick distribution and counts required to retain about
30/60% projected grass coverage. Keep the R8 plant dimensions, green/dry
shaders and sunny soil. Earth and Oasis remain byte-identical R8 images.

## Method

Retain R9's periodic patch centres, radii, seed and candidate field. Before
ranking roots, normalize the density weights to mean 1 and mix them equally
with uniform density: `weights = 0.5 + 0.5 * weights / weights.mean()`.
This reduces the density contrast between patch centres and their surrounds.
Do not interpolate rendered images, enlarge blades or recolour plants.

The seed is 26090609, with 38 centres on a 16 m periodic field, Gaussian
radii 0.48–0.85 m and raw background weight 0.18. Rank existing R8 candidates
by exponential weighted sampling without replacement. Source-index plant
dimensions, orientation and material recipe remain unchanged; positions
change intentionally. Patch contributions wrap across field boundaries and
have no per-tile margins. Coverage is recalibrated from rendered isolated
alpha to within 0.5 percentage point of the targets.

The manifest's inherited scatter-append parameters describe the underlying
R8 candidate field, not an unchanged R7 placement prefix in R10. Current
ranking, centres and blend strength are in `distribution_r10`; Earth/Oasis
placements reference the exact R8 manifest.

## Reproduce and review

First reproduce R8's cache/manifest/protected images and R9's comparison
images if absent. The sources remain the same verified CC0 materials.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r10.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r10.py
```

Evidence is in ignored `work/mediterranean_grass_r10/`, with copies in
Downloads/Byzantine Mediterranean Grass R10. Review the native main board
and source-pixel closeups. The comparison has R8 on the left, R10 in the
middle, R9 on the right. No optional additional sharpening is applied.

Checks verify source hashes, alpha coverage targets, unchanged source-index
plant heights, camera/light/material settings, bare-soil control and exact
Earth/Oasis image bytes. Fixed 32×32 source-pixel window coverage variation
must fall between R8 and R9 for both changed families. This is a distribution
measurement, not visual acceptance or a native tile seam test.

Author review pending. Installed landscape, trees, houses and runtime stay
unchanged. Native variants, transitions and tile joins remain separate work.

## Results and inspection

Thin covers 30.14% with 8,704 roots; Thick covers 59.91% with 22,087 roots.
Oasis remains 90.12%, Earth 0.016%, from the protected R8 images. Plant
heights remain 5.88–12.04 native pixels. The dirt-control maximum difference
is 1/255 per channel, mean 0.0000134/255. Source/protection/coverage checks
pass; the headless Blender pass took about one minute.

Window coverage variation falls between the references for both families:
Thin standard deviation R8 0.1401 / R10 0.1884 / R9 0.2230; Thick
0.1326 / 0.1820 / 0.2415. This supports the limited claim of intermediate
grouping, not subjective visual acceptance.

Inspected the three-column native comparison and main native/source board.
Both changed families show less distinct empty patches than R9 while retaining
more local grouping than R8. No row layout or per-tile margin was introduced.
State remains PROPOSED for the author's distribution review, not installed.
