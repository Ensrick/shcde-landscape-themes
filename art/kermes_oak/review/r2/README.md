# Oak fall R2 — PROPOSED, 2026-10-07

Author request: dense branches should give way on impact, spring back and settle.
This is a fall-only correction, not approval of a new complete sprite export.
The complete R1 and staged runtime/package are preserved; R1's fall is now awaiting
this correction. Do not deploy that older staged patch as the current art.

Review `felling_spring_four_views.gif`, `felling_before_after.gif` and
`felling_all_growth.gif`. Clips use native pixels and root alignment, with a
settled hold. Durations are illustrative; actual game timing is untested.

## Changes

The trunk reaches83.5°, rebounds to79.2°, then settles at the original82°.
The complete fall was retimed within the same8 native poses (6 for saplings) so
contact, compression, recoil and the final pose are all represented. Branches
use a coherent flex field derived from Jagobo's human-authored WindSwayAnimation,
reoriented into contact/recoil. The field damps through a small second settle.
This is deterministic authored spring motion, not a calibrated rigid/soft-body
physics simulation or a claim of species-specific stiffness.

Original standing leaf/bark meshes provide nearest-vertex correspondence after
the disposable cut/weld. Cut-cap vertices do not receive donor flex. Lower stem
flex is suppressed smoothly; whole leaf-card connected components receive any
additional contact correction together. The rooted stump never moves.

At the final pose, the fall meshes return exactly to R1's ground-contact shape.
This preserves the handoff into crown removal, logs and stumps, without a new
pose jump. Standing/wind/growth, harvested meshes, withered tree, materials,
texture maps, lighting, cameras and the staged tree palette code are unchanged.

## Checks and retained failed attempt

- Source R1 scene:
 `56544bb29059676fb256825c7ce348335281efc30304dfc0535c13867e27824f`.
- R2 scene:
 `f8fa37b870ebf58d1cc2d15b1d727937fc62a28e26160e573640c8e4370b1cbe`.
- Reopened97 quarter-frame samples: minimum ground z0.00442166m; no ground
 crossings, finite vertices and unchanged fall topology across all four ages.
- Independent source comparison at poses1/13/24/25: non-fall evaluated geometry
 unchanged; material/light inventories unchanged. Final world-space error
 exactly0m; final corner-normal error also0. Builder fingerprints all unrelated
 base/key geometry/UVs. Three final renders match R1 pixel-for-pixel; the fourth
 differs by one channel level in one pixel (final_render_checks.json).
-32 Cycles sheets, each with all4 ages, from all4 native cameras; review crop
 clipping checks pass. No rescaling or raster animation deformation.

The first attempt cleared integer poses but sapling leaves crossed the ground
at pose10.25 (-0.0022336m). Its scene/manifest and render metadata are retained
locally with `_rejected_integer_contact` suffixes. The correction uses a small
contact-only cushion, scaled by age and damped to zero at the protected endpoint.
Do not replace the between-key check with integer-frame tests or relax its ground
threshold to hide this failure.

## Endpoint precision lesson

A later audition passed geometry to a micrometre tolerance but changed final
split normals, especially on compressed branch surfaces. The actual source
contact weight was0.9999997615814209, not exactly1.0. Rounding it to1 changed
world geometry by under a micrometre, but maximum corner-normal component change
was1.9539. Retaining the original contact key with its exact saved coefficient,
and making all added residual spring keys zero at the endpoint, removes both
errors. The independent check now compares the source's final normals as well
as vertices, followed by a same-camera rendered-pixel comparison. Preserve the
rejected private auditions; do not describe geometry tolerance alone as proof
of unchanged shading. This is a measured local failure, not a general physics
or material-quality benchmark.

## Reproduce

Requires the verified R1 source scene from `art/kermes_oak/README.md` and its
unchanged source inputs. Use Blender5.2 headlessly,2 threads; no desktop/game.
Preserve an existing R2 candidate before retrying (builder refuses overwrite).

```powershell
blender -b -t 2 --python-exit-code 1 --python tools/spring_kermes_oak_r2.py
blender -b -t 2 --python-exit-code 1 --python tools/check_kermes_oak_spring_r2.py
blender -b -t 2 --python-exit-code 1 --python tools/render_kermes_oak_spring_r2.py
python tools/preview_kermes_oak_spring_r2.py
```

Local scene: `work/kermes_oak_r2/lifecycle.blend`. Review JSONs pin the scene,
render/preview recipes, source attribution and check coverage. Source Jagobo,
Animated Oak Trees, CC BY4.0: attribution and original source hashes remain in
the R1 intake/registry and CREDITS. Additional R2 change: borrowed branch-wind
flex for damped ground-contact compression/recoil. No source archive is shipped.

## Next

Author reviews rebound amount and timing. After approval, freeze this scene,
render the changed fall poses into the complete tree package, verify every
growth stage's native frame IDs/pivots and existing harvested handoff, then rebuild
the staged installation patch with current art and a committed guarded installer.
Never silently substitute this fall review for an author-approved FINAL export.
