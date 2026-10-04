# Actual 3D grass on flat Earth — R4, 2026-10-04

State: PROPOSED, not installed. Author rejected R3's textured groundcover:
"Wrong! Actual grass!" and "Where are the visible 3D grass blades?"
R3 material-patch trials are rejected and must not be installed as the solution.

## What changed

R4 returns to exposed Withered Grass soil and instances the supplied Grass
Medium 01 and 02 meshes on it. There is no Leafy Grass cover shader or extra
painted grass patch. Medium/large clumps from library 01 join the library 02
plants; earlier tiny, aggressively reduced clumps did not read as visible grass.

8–12 source clumps per tile, spread over jittered sites, 1,517 instances over
152 frames. Source mesh heights are uniformly scaled to approximately 5.16–9.87
native pixels. Instances retain their original proportions and blade geometry.
The ground remains exactly four coplanar vertices at Z=0, without displacement
or normal-map relief. All native sprite dimensions and pivots are unchanged.

The measured grass-only alpha coverage averages 17.98%, ranging 6.28–28.58%.
Every frame contains grass. These numbers describe visibility, not author
acceptance or a guarantee of in-game readability under all conditions.

## Review evidence

`work/custom_grass_mesh_r4/actual_grass_evidence.png`:

- Top left: native-scale field with soil and actual source-mesh grass.
- Top right: the same grass render with soil camera visibility disabled.
- Bottom: four single-frame details from the original 4x Cycles renders,
  not native sprites enlarged with interpolation. The above field remains the
  honest native-scale readability check.

The grass-only pass proves that visible foliage comes from instantiated meshes.
It is not a replacement game sprite. The final game sprites retain the ground.
No game files have changed. Downloads copy: `Byzantine Actual Grass R4`.

## Reproduce

```text
blender -b --factory-startup -P tools/custom_grass_mesh_r4.py -- --type earth --ss 4 --samples 24
python tools/finish_grass_mesh_r4.py
```

Input hashes and each source clump/transform are in `recipe.json`; checks and
native-sized sprites are in the ignored output directory. Source CC0 licences
were verified and recorded in existing `CREDITS.md` grass rows.

Still pending: author review of density, height and colour; Earth-and-Stones,
mixed-family transitions, installation and in-game acceptance. Keep L-06 open.
