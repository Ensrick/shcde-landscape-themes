# Mediterranean terrain contrast and sharpening R2 - 2026-10-06

State **PROPOSED**. Review-only full-field finish of Rocky R2 `e0e6f94`.
No native tile package, runtime change, installation or in-game acceptance.
Original PBR maps, 3D scenes, placements, cover and source renders are preserved.

Author: "our colors are a bit too bright actually for the dirt", "Try applying
both now", then "The stronger finish helps, but we need it to be even stronger,
and perhaps more plants and rock types". This round implements stronger contrast
and sharpening. More source plant/mineral types remain an open separate experiment;
no additional variety is claimed from this image finish.

## Reproduction

```text
python tools/finish_mediterranean_terrain_r2.py
```

Needs NumPy/Pillow, existing Rocky R2 fields/manifests and diagnostic R1 reference
crops. Writes ignored `work/terrain_finish_r2/` and copies the review to Downloads,
`Byzantine Terrain Contrast R2`. Native game pixels are comparison references only,
never mod texture inputs. No generative image model, invented image detail/noise or
new third-party assets. Registered source asset/hash gate runs for all five families.
Manifest records recipe, source/output hashes, checks and review state.

2048x1024 source RGBA is downsampled **once** to512x256 Lanczos and verified against
the preserved R2 native field. Every filter acts on that complete field before
review crops; do not run spatial filters independently on cut tile sprites.
Outer field filtering reflects pixels: production requires real overscan beyond
the exported patch. This review does not certify mixed-family transition seams.

Common luminance recipe (sRGB encoded image values, not linear radiometric light):

- Contrast gain1.16 about155.
- Additional offset-8 multiplied by1 minus the downsampled **3D-rendered grass
  alpha**. This shifts exposed non-grass ground, including stones, slightly darker;
  it is a common coverage rule rather than hand-painted or family-specific grades.
- Native fine unsharp sigma0.65px, gain1.6. Fine fluctuations have a0.8-value dead
  zone with a1.6-value ramp, as in R1.
- Local detail sigma3px, gain0.9. Combined detail bounded to+/-32 image values.
- Add total luminance delta equally to RGB, round/clamp to8bit. Chroma differences
  retained until channel clipping; alpha and field dimensions exactly unchanged.

## Checks and visual review

| Family | Mean luma before / after | p90-p10 before / after | Fine RMS before / after | Any-channel clipping |
|---|---:|---:|---:|---:|
| Earth |177.08 /172.76 |22.77 /48.35 |4.13 /11.92 |0.88% |
| Rocky |174.72 /170.37 |32.27 /68.06 |6.56 /15.76 |2.67% |
| Thin |157.85 /153.34 |51.25 /98.12 |5.97 /16.05 |0.95% |
| Thick |139.45 /134.04 |50.42 /100.92 |6.00 /16.63 |2.32% |
| Oasis |125.54 /120.13 |32.28 /73.78 |5.06 /15.21 |4.28% |

Whole-field metrics differ from R1's centre-crop measurements. These numbers are
not quality targets. Detail clamp affects2.56-11.18% of detail deltas; retained
limits prevent unconstrained amplification. Clipping and bright edge fringes remain
author review items, particularly green Oasis and pale limestone highlights.

Inspected actual-pixel comparison, all-five field board and scale proof. Vegetation
and rock edges read much more clearly and soil gains texture; soil still lacks the
larger aggregate/crack forms of the native material. No claim of recovering source
detail that was not rendered. Proposed next variety should change3D source assets
or material features with licence registration, not add fake noise to the sprites.

## Independent scale audit

Author questioned whether native reference crops were zoomed relative to ours.
They were not enlarged. Verify the **world area**, not merely crop dimensions:

- `render_ground.py`: tile side S=1m, PPU=64/sqrt(2), elevation30deg.
- Actual R2 camera setup inherited via R1 from `render_dirt_arid_r4.py`:
  ortho width512/PPU metres,2048px source, reduced to512px.
- Thus1m-square ground tile projects to64x32px, exactly the reference sprite
  footprints and32/16px assembly increments. Unity reference PPU64 is engine
  metadata and is **not** used as the Blender pixels-per-metre constant.
- R1 stock and ours crops both192x96px;4x source reduction is not stock zoom.

`tile_scale_check.png` places identical64x32 diamond guides on the two unscaled
samples. Guides show footprint size, not the exact asset boundaries/phase. Native
references have larger material features and, in some families, different relief;
equal footprint scale does not make their grain/density or shadow geometry matched.
Earlier brightness-normalized fine-contrast ratios remain local style comparisons,
not a matched-content test or a whole-game reference-quality score.
