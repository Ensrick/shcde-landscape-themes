# Terrain scale, cover and earthy soil R4 — 2026-10-07

State **PROPOSED**, preview only. Installed0.2.7 remains unchanged. This follows
the author's first in-game ground R1 feedback, not a replacement of its history.

The shared-soil method is positively reviewed; the detail scale, brightness and
coverage are not. Author: “90% looks like100%”, requests25/55/80% for Thin,
Thick and Oasis,25% larger blades and stones, and an earthy rather than sandy,
bleached ground. Keep Earth2% and Rocky5% coverage. Retained native rock art
needs a paler limestone surface; new original stones need a modest brightness
reduction. Grassy marsh pieces were left native in R1 and need separate review.

## Reproduce

Use headless Blender; do not launch the game or control the desktop.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_rocky_r3.py -- --type earth --samples 64
python tools/preview_terrain_scale_r4.py --terrain <game>/BepInEx/plugins/LandscapeThemes/themes/byzantine/terrain
```

The renderer also accepts `--family earth`, `rocky`, `scrub`, `thick_scrub` or
`oasis` to render one family at a time; these write separate source folders.
The preview reads all five family manifests directly, not the single-family
summary overwritten by a later invocation. Production exporters have not been
updated; do not install these continuous fields as finished native tile sets.

## Concrete changes

- Frozen RockyR2 assembly (verified Poly Haven CC0 Dirt and Grass Medium01/02)
  with the same camera, bright shared sunlight, source alpha/UV/normal/roughness,
  independently varied green/dry plants and procedural blade detail.
- Existing grass object scales multiply by1.25. Rendered isolated alpha, not
  simply object counts, calibrates coverage. This measurement is projected
  silhouette coverage; perceived greenery after shrinking/sharpening can differ.
- Existing original limestone variants/placements remain. Scale stone axes and
  buried depth by1.25 about their ground anchors; keep real grass holdout
  occlusion. Reduce stone shader linear Value to0.88. No floating sprite layer.
- Reduce grass counts to retain the requested cover, preserving the periodic
  small-clump distribution and independent stone layout per family. No tile
  insets, density rows or whole-tile recolouring.
- Downsample the continuous2048x1024 field once to512x256, apply the unchanged
  strong R2 native contrast/sharpening recipe, then adjust exposed-soil RGB by
  [-35,-30,-23]. Installed R3 used[-14,-14,-14] at this step. The larger red
  reduction removes some sandy/golden cast. Solid grass/stone pixels stay
  unchanged by this final soil adjustment; mixed pixels change proportionally
  to approximate soil coverage from grass and visible-stone render alpha.
- Retained rock sample grade raises middle/high surfaces, halves colour cast
  and adds a restrained warm chalk tint. Exact alpha and darkest shadow RGB
  retained. This is a grade proposal on local Firefly derivatives, not a
  newly licensed texture or approved full772-frame export. Native GM12 source
  references are resolved from the installed table, not misread as missing PNGs.
- Native Marsh17-28 are entirely grassy-looking artwork. Proposed RGB comes
  from the new Oasis field; alpha, native canvas and pivot remain. Wet/reed
  frames1-16/29-152 stay native. Native neighbour/routing conditions are not
  established by these isolated sprite previews. R1 left all Marsh native,
  which was consistent with the earlier preservation instruction but did not
  address the grassy-edge appearance reported in the game.

All original scripts and approved source fields remain untouched. Imported
source maps and original recipes are checked against the asset registry;
CREDITS.md records the reused sources. No new download or raster generation.
Firefly reference derivatives and rendered output remain ignored/local.

## Review and limits

Outputs: `work/terrain_scale_r4/`, copied to Downloads as
`Byzantine Terrain Scale R4`. Installed-source fields and proposed fields are
shown at identical native pixel scale. The separately labelled detail sheet is
an identical2x nearest-neighbour crop enlargement on both sides. Camera scale
is preserved, so larger detail comes from geometry rather than image resizing.
These fields are source material reviews; actual macro-piece placement, slope
coverage, changed marsh routing, map orientation and live runtime lighting
remain untested for this candidate. Author appearance approval is pending.

The original0.2.7 game files and rollback backup are preserved. Source manifests
record family render inputs, placements, material recipes and calibrated alpha;
the review manifest records output hashes, colour metrics, rock/marsh changes
and unchanged-alpha checks. Final measured results are recorded below after
render inspection.


## Measured and inspected result

| Family | Requested grass alpha | Measured | New root count |
|---|---:|---:|---:|
| Earth | 2% | 2.08% | 289 |
| Rocky | 5% | 4.92% | 784 |
| Thin | 25% | 24.71% | 4644 |
| Thick | 55% | 55.03% | 13043 |
| Oasis | 80% | 79.81% | 23361 |

All five family provenance checks pass against the registered source bytes.
Independent comparisons against each preserved RockyR2 manifest verify the1.25
plant-height ratio, stone basis scaling and unchanged horizontal stone anchors.
Earth mean native luminance falls from159.04 to142.70 while fine-detail RMS
remains11.90. Rocky fine RMS rises from15.83 to16.79 with the larger details.
This quantifies the candidate change, not artistic approval or game appearance.

Inspected: grass comparison, Earth/Rocky comparison, retained rock comparison,
and all12 marsh grass pieces. Nine rock samples retain exact alpha and deepest
shadow RGB. Twelve marsh grass samples retain native alpha/canvas/pivot; the
other140 Marsh frames are not replaced. Grass crop comparisons use matching
scale on both sides. Both scripts parse and all native fields are fully opaque
512x256. All2,805 installed0.2.7 reference file hashes remain unchanged.

Review images: `grass_comparison.png`, `earth_rocky_comparison.png`,
`grass_detail_2x.png`, `retained_rocks_comparison.png`,
`marsh_grass_comparison.png`. Geometry checks: `geometry_checks.json`.
The Downloads folder contains these plus the candidate fields and manifest.

Status: PROPOSED. Author review pending; no runtime, installation, objects,
trees, houses or game changes in this round. Native tile exporter integration,
all terrain joins/elevation and new marsh draw routing remain follow-up work.
