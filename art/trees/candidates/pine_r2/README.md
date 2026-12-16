# Pine 02 — R2 wind and cut-down review

2026-10-02. The author liked the R1 tree and requested more wind, all four ages
from four angles, and a first cut-down animation/appearance. R1 is preserved.
Author feedback after reviewing R2: "Nice, that looks good" (2026-10-02).
Next: complete the native progressive harvest/depletion appearances before export.

## Review files

- [All 16 standing views](../../review/pine_r2/pine_growth_16_views.png)
- [Stronger normal wind — all 16](../../review/pine_r2/pine_wind_normal_all_views.gif)
- [Gust wind — all 16](../../review/pine_r2/pine_wind_gust_all_views.gif)
- [Cut-down animation — all four ages and views](../../review/pine_r2/pine_fall_all_views.gif)
- [Final felled appearances — all 16](../../review/pine_r2/pine_felled_16_views.png)
- [Initial log/harvest/stump appearances](../../review/pine_r2/pine_harvest_stages.png)
- [Cut-surface close-ups](../../review/pine_r2/pine_cut_details.png)

These are actual offline Blender renders. Camera angles are 45°, 135°, 225° and
315°, all at the same 30° elevation and orthographic scale. The four columns are
sapling, young, medium and full grown. The models and fall direction stay fixed;
the camera moves around them. These angles are review coverage, not four directions
already integrated into the game's tree renderer.

## Changes and preservation

- Wind displacement increased to **2.4× R1** at every age. Maximum full excursion
  is approximately 0.229, 0.260, 0.290 and 0.321 world units, respectively.
  The same continuous displacement field acts on bark, caps and foliage. The
  bottom 10% remains pinned. No independent leaf flutter is added in this round.
- Standing shapes, topology, UVs, and source materials are unchanged. Original
  source downloads and the R1 scene are untouched; scripts check the R1 SHA-256.
- The actual trunk is split at an age-scaled cut plane. It produces a rooted
  stump and falling tree, each capped with an exposed-wood surface. Source bark
  UVs survive the cut. Procedural ring shading is only on the new cut surfaces.
- The upper tree tips with acceleration, makes crown contact, then has a small
  recoil and settles. Its end angle is determined from actual mesh vertices;
  the thick crown supports the trunk slightly above horizontal. This is an
  authored rigid fall, not simulated branch physics or a breaking-trunk sim.
- Three shortened/debranched log appearances use 60%, 38% and 20% of the available
  trunk length. Disconnected source branches are removed by retaining the connected
  stem that reaches the ground. These tapering logs settle flat on their own bark
  geometry, just beyond the rooted stump. These are initial harvest examples,
  not a completed match to every native resource frame.

## Timing and validation

The saved scene has 25 standing excursion poses and a separate 24-pose fall.
Wind GIFs use the inspected native normal/gust pose sequences at an illustrative
100 ms per native step. Fall review plays at 80 ms per pose, with extra pauses at
the beginning/end. The native game's 8-/6-pose fall sampling and measured timing
remain a later export step; these GIFs are not evidence of game playback.

[Saved-scene checks](saved_scene_checks.json) reopen the packed blend and verify:

- All 24 standing meshes retain their exact R1 Basis coordinates, polygon counts,
  UV data and material assignments; wind deltas match the 2.4× recipe.
- All four ages × 25 wind poses: protected root drift is zero.
- All four ages × 24 fall poses: stump drift is zero and falling geometry stays
  above the ground; the upright cut seam meets within numerical tolerance.
- Each harvested log's actual transformed vertices remain above ground.

The render composer also checks that every wind/fall frame has an alpha margin
inside the outer canvas. Numerical checks supplement visual review; they do not
make this an approved or game-ready asset. Ground-contact geometry is checked,
but ground shadows are not exported yet.

## Reproduce, without opening Blender UI

Run from the repository root with Blender 4.4 and Python/Pillow:

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe'
& $blender --background --disable-autoexec -t 2 --python art/trees/build_pine_r2.py
& $blender --background --disable-autoexec -t 2 --python art/trees/check_pine_r2.py
& $blender --background --disable-autoexec -t 2 --python art/trees/render_pine_r2.py -- --mode all
& $blender --background --disable-autoexec -t 2 --python art/trees/render_pine_r2.py -- --mode detail
python art/trees/compose_pine_r2.py
python art/trees/check_pine_reviews.py
```

The renderer uses Cycles, fixed sampling seed, the R1 lighting, and OptiX denoising
when supported. Raw 1536×512 four-age frames are ignored intermediates; final
review sheets/GIFs are reproducible. Existing raw frames are reused: after changing
the build or render settings, clear **only this round's `_frames` output** before
rerendering. Do not mix frames from different revisions.

The saved `pine_growth_wind_fall.blend` is packed and local-only. No installed game
files, runtime hooks or atlases changed. Native 148-image coverage, masks, shadows,
sprite pivots and theme-scoped routing remain on the [tree work queue](../../README.md).
Keep source-model licensing restrictions from that guide with any eventual release.
