# Grass R11: more numerous smaller clusters, 2026-10-06

State: PROPOSED preview; no native tile export or installation.
Immediate reference: R10 `881efa4`, preserved. Protected plants/soil and
unchanged Earth/Oasis images remain based on R8 `33183fb`.

Author: "Ok, I was thinking more and smaller clumps rather than large and
bigger." This changes the size and number of distribution clusters, not
the individual grass blade dimensions.

## Change and protected scope

Thin/Thick use 152 patch centres instead of 38, with Gaussian radii
0.24–0.425 m instead of 0.48–0.85 m. Four times as many half-radius
patches retain comparable total influence area. Place centres with a
periodic best-of-32 candidate search so adjacent small patches are less
likely to merge into broad islands. The centres have no tile-grid alignment.

Keep R10's equal blend of normalized patch density and uniform density:
`weights = 0.5 + 0.5 * weights / weights.mean()`. Seed 26090609; raw
background weight 0.18; 16 m period. Rank existing R8 candidate roots by
exponential weighted sampling without replacement and calibrate actual
isolated-alpha cover to about 30/60%, within 0.5 percentage point.

Preserve source-index plant dimensions/orientation, source PBR maps,
green/dry shaders and dry selection, sunny dirt, camera, lights and normal
finishing. Earth/Oasis are explicitly copied from R8 and verified byte for
byte, with their placements referenced from its manifest. Change 3D root
placement only; do not shrink grass pixels or recolour rendered sprites.

Inherited scatter-append parameters describe the R8 candidate field, not
unchanged R7 positions in this round. Current cluster parameters and root
ranking are in `distribution_r11`.

## Reproduce and review

Reproduce R8's cache/manifest/protected images and R10 comparison images
first if absent. Sources remain the same verified CC0 materials.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r11.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r11.py
```

Evidence: ignored `work/mediterranean_grass_r11/`, copied to Downloads/
Byzantine Mediterranean Grass R11. The main board shows native-scale fields
and actual source-pixel detail crops. The comparison shows R10 on the left
and R11 on the right. No optional extra sharpening is applied.

Checks cover source hashes, alpha targets, source-index plant heights,
camera/light/shader settings, approved soil control, exact Earth/Oasis
images and actual cluster count/radius bounds. Local coverage variation is
reported for comparison, not treated as proof of cluster size or appearance.
Native tile joins and transitions remain separate verification work.

Author distribution review pending. Installed landscape, trees, houses and
runtime remain unchanged.

## Results and inspection

Thin measures 29.99% cover with 8,998 roots; Thick 60.12% with 23,054.
Oasis/Earth remain 90.12% / 0.016%, with exact R8 image bytes. Plant height
is still 5.88–12.04 native pixels. Source, protection, count/radius and
coverage checks pass. Soil-control maximum delta is 1/255 per channel,
mean 0.0000111/255. Blender completed the changed-family pass in about
69 seconds.

Inspected the R10/R11 native comparison and the main native/source board.
R11 breaks up the broad density areas into finer, more evenly distributed
small groupings. Thick retains connecting grass; Thin exposes more soil.
The blade geometry itself was not shrunk. Window coverage standard
deviation is 0.1711 Thin / 0.1619 Thick (R10 0.1884 / 0.1820), reported
as distribution evidence only. This round remains PROPOSED for the author's
review; tile seam/export and in-game appearance remain untested.
