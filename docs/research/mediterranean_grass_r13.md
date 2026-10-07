# R13: common sunlight and original limestone, 2026-10-06

State: PROPOSED preview. Not a native tile export or install. Preserve installed
landscape and all earlier review rounds. Houses remain paused.

Author approved R11's smaller-cluster layout (`91a65c7`): "Great, I think we
have it." Approval scope is distribution, not the new lighting or stones.
The author requested brighter sunlight applied to **all ground types**, then
small stones on all grasses. Legacy downloaded stones have no verified exact
source/licence; the author instructed: "make some yourself if you can't find it
and use it." See `../ASSET_PROVENANCE.md` for the audit and new import gate.

## Shared lighting and protected inputs

`tools/mediterranean_terrain_lighting_r12.json` is the one preset for the new
Mediterranean terrain: Sun energy 5 → 8, unchanged sky strength 1.65 and warm
sky RGB 0.84/0.82/0.75; sun rotation 40/0/-72 degrees, angle 4 degrees;
Standard view transform, None look, exposure 0, gamma 1. No family exceptions.
Rocky and future ground overlays must use this preset too; this round renders
the four current families, not new rocky sprites. This intentionally supersedes
the earlier rule preserving R5's exact rendered lighting. Its soil shader/maps,
4 m scale, flat four-vertex plane, camera and light sharpening remain unchanged.

All four families are re-rendered. Thin/Thick preserve R11's exact plant
transforms; Earth/Oasis preserve R8's. Keep half-size R8 blades, green/dry
shaders, variation seed, per-plant dry selection and 30/60/90% alpha targets.
Thin/Thick use 152 periodic patch centres and 0.24–0.425 m radii. Lighting
changes scene illumination, not painted sprite pixels or the shader palette.

## Original stone recipe

`tools/create_mediterranean_stones.py` constructs five bmesh icosphere-derived
shapes, with coherent asymmetric radial perturbations, additional small vertex
variation, flattened proportions and angular flat-normal faces. It builds a
matte procedural limestone material: roughness 0.88, specular IOR level 0.17,
colour-noise scale 6/detail 3, warm grey palette [94,89,77], [137,132,113],
[172,165,145], fine bump scale 42/detail 2, strength 0.28/distance 0.025.
No old downloaded geometry or texture is imported.

Seed 26090612. Scatter 64 roots over a periodic 16 m field, best of 16 candidates
with periodic distance, random rotation, width 0.18–0.40 m, bottom buried by
0.065 of size. No tile-edge inset or grid placement. Same stone placements on
Thin/Thick/Oasis, with natural occlusion by denser grass. Earth gets the common
sunlight but no extra stone overlay. Full stone matrices and parameters are in
the manifest. A first pale/rounded probe was rejected by the agent and retained
in ignored `work/mediterranean_stones_r13_initial/`; only the refined version
is the current candidate.

## Reproduce

Restore the credited ground packs in their recorded `assets_src/` locations.
Reproduce R8's scatter cache/manifests and R11's approved layout from their
documented scripts first if absent; those ignored recipe inputs are required.
Earlier rounds remain unchanged. No desktop or game launch is involved.

```text
blender -b --factory-startup --python-exit-code 1 -P tools/render_mediterranean_grass_r13.py -- --type earth --samples 64
python tools/preview_mediterranean_grass_r13.py
python tools/check_asset_provenance.py --manifest work/mediterranean_grass_r13/manifest.json
```

R12 is the shared-light renderer underneath R13. Its first assembly probe exposed
a shallow-copy aliasing bug; the fixed version deep-copies the combined manifest.
The successful R13 run uses the fixed source. String-based wrappers assert each
insertion anchor appears exactly once; a changed reference must stop for review,
not silently apply an approximate patch. Dense grass uses 128-root collections
and two passes (clustered Thin/Thick, uniform Earth/Oasis) to avoid moving or
toggling tens of thousands of individual objects for every family.

## Verified results and review

| Family | Isolated grass cover | Mean native luminance, R11 → R13 |
|---|---:|---:|
| Earth | 0.016% | 142.36 → 159.21 |
| Thin | 29.99% | 127.24 → 141.80 |
| Thick | 60.12% | 113.80 → 126.48 |
| Oasis | 90.12% | 103.42 → 114.77 |

These are whole-field image averages, including stones where present, not
isolated matched-grass brightness measurements. Native near-white RGB fraction
is zero in all four. Isolated stone alpha covers 1.90% of the field. The two
independent bare-soil controls agree within 1/255 per channel, mean difference
0.0000129/255. Exact grass transforms, camera, materials, alpha coverage, shared
light preset and actual input hashes pass. Provenance rejects the unverified
legacy stones, missing registration and changed registered hashes, including
Windows backslash paths; all used original/third-party art inputs pass.

Blender 5.2 Cycles completed the final render in about 134 seconds. Inspected
the three-family native/source board and the four-family R11/R13 comparison.
Stones are smaller and less white than the rejected probe, with readable planar
shading; dense grass hides part of them naturally. Current brightness/stone
appearance awaits author review. No native joins, mixed tile sizes or terrain
transitions are certified by this continuous-field preview.

Evidence in `work/mediterranean_grass_r13/`, copied to Downloads/Byzantine
Mediterranean Grass R13: current source/native/detail PNGs, manifest with source
hashes/placements, checks with output hashes, changes.md and comparison boards.
