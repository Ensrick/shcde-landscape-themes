# Visible groundcover on flat Earth — R3, 2026-10-04

State: PROPOSED, not installed. Author asked "where's the grass covers?"
after reviewing R2. R2 had only small source-mesh tufts averaging under 1%
alpha-weighted coverage, which did not satisfy the visible-cover request.

## Inputs and method

- User's Grass Medium 01 and 02 models, from the existing CC0 source folders.
- User's `leafy_grass_4k.blend.zip`: this is a ground material with diffuse,
  roughness, normal, displacement and mask textures, not a separate plant mesh.
- User's Withered Grass source for the exposed dry ground.

The supplied Leafy Grass diffuse is blended into irregular patches through
the Blender ground shader. Noise is sampled in world coordinates, so it is
continuous across pieces of each macro. Colour is warmed toward olive green
for readability against dry soil. The plane has no displacement or normal-map
input. It stays a four-vertex coplanar tile at Z=0, with the same projection.

Grass meshes are clustered around three scattered centres, 14–18 instances
per tile. Complete source meshes receive only translation, Z rotation and
uniform scaling. This keeps the grass short without squashing or bending it.
Neither source images nor source meshes are rewritten.

## Reproduce and review

```text
blender -b --factory-startup -P tools/custom_ground_cover_r3.py -- --type earth --ss 4 --samples 24
python tools/finish_ground_cover_r3.py
```

Ignored output `work/custom_ground_cover_r3/`: comparison, all 152 native-size
frames, source-object inventory, recipe, input hashes, grass-only renders and
checks. Review copy: `Downloads/Byzantine Groundcover R3`.

152 flat ground meshes and 2,413 grass instances checked. All final sprites
keep native dimensions/pivots and opaque ground diamonds. Mesh-only alpha
coverage is about 4.46% on average; it does **not** include the groundcover
material patches and must not be reported as their coverage.

Compare readability and patch colour visually before installing. Density and
colour remain author-review decisions. Earth-and-Stones and transition review
remain open. No game files have changed.

Source: https://polyhaven.com/a/leafy_grass, Charlotte Baglioni, CC0, verified
on the official asset page and https://polyhaven.com/license on 2026-10-04.
See the CREDITS.md entry and recipe hashes. Verification concerns licensing;
no downloaded remote checksum match is claimed for the local blend.
