# Pine 02: first growth and wind candidate

2026-10-02. Chosen from the author's downloaded `Pine.blend`, by philogixstudio.
This is a generic pine candidate for the Byzantine landscape, not a verified
botanical reconstruction of Aleppo pine. Source and licensing are in the
[tree guide](../../README.md).

## Review

- [Four growth stages](../../review/pine_r1/pine_growth.png)
- [Mature pine from four angles](../../review/pine_r1/pine_turnaround.png)
- [Normal wind](../../review/pine_r1/pine_wind_normal.gif)
- [Gust wind](../../review/pine_r1/pine_wind_gust.gif)
- [Wind extremes](../../review/pine_r1/pine_wind_extremes.png)

The saved, packed review scene is `pine_growth_wind.blend` alongside this file
(local-only, ignored). It has one named collection for each age. Initially only
the mature stage is visible. To inspect another stage, toggle its collection's
mesh visibility; the render helper handles this by `growth_stage` metadata.
Scrubbing frames 1–25 shows the wind excursion. The native playback is a separate
forward/backward sequence, shown in the GIFs, not a straight loop of those frames.

Changes:

- Selected the six `Pine 02_*` parts. Adult mesh topology and UVs are preserved;
  normalized parent transforms and a root marker replace the source display layout.
- Reconnected supplied colour, normal, opacity and roughness textures. Packed review
  maps at up to 2048 pixels; original downloads and unpacked maps are unchanged.
- Adapted source material brightness to this project's landscape lighting. Source
  bark/cap HSV Value was 0.25, candidate is 0.62; foliage 0.75 becomes 0.95. The
  diffuse textures remain the source artwork. Cap gloss is inverted to roughness.
- Four relative heights: 38%, 60%, 80%, 100%; relative widths 42%, 62%, 82%, 100%.
  Juvenile crown start is lowered relative to its height, instead of only shrinking
  the adult uniformly. Branch/leaf density is still inherited from the source.
- Named fixed roots, trunk/branches, branch caps and foliage meshes. A continuous
  deformation field bends the upper tree gently while keeping the bottom 10% fixed.
  Connected bark/cap/foliage use the same field to avoid separating attachments.

## Actual checks and limits

- Source SHA-256 matches the prior read-only audit.
- Reopened the saved scene and checked all 25 poses across all four stages. Maximum
  measured movement within the protected bottom 10%: **0 m** for every stage.
- Each stage has six meshes and 169,117 polygons. Mature height is provisionally
  6.6 landscape world units; it has not been approved for gameplay scale.
- Full wind excursion at the tip is approximately 0.096–0.134 world units by age.
  This is a simple deformation prototype, not a physical branch simulation.
- Cycles, orthographic 30° elevation/45° azimuth, the existing ground pipeline's
  sky/sun settings. Four views were rendered. Shadows inside the tree are rendered;
  a ground-shadow export has not been implemented.
- GIFs use the verified native normal/gust **pose order**, with an illustrative
  100 ms per native step. Exact installed-game timing still needs validation.
- Current review covers standing appearance and gentle wind. Stumps, cut faces,
  falling, harvested-log stages, masks, full atlas, editor placement and deployment
  are **not completed**. The next art step is the mature cut/fall action after review
  of this tree, then the equivalent smaller-age states.

Numeric root checks do not certify natural motion or botanical accuracy. Author
review of silhouette, colour, growth proportions and movement remains outstanding.

## Reproduce

1. Extract the supplied `Texture.rar` to `art/trees/_work/pine`, retaining its
   `Texture/` directory. Keep the downloaded `Pine.blend` in Downloads.
2. Run `build_pine_candidate.py` with Blender 4.4 in background mode and autoexec
   disabled. It rebuilds from the source hash, not from an already modified scene.
   `--pilot` builds just the mature material check.
3. Run `render_pine_review.py` the same way for growth/turnaround stills and saved
   scene checks. Run it again with `-- --wind` for 25 mature wind poses.
4. Run `compose_pine_review.py` with ordinary Python and Pillow for labelled sheets
   and the native-order GIFs. Its input frame PNGs are git-ignored intermediates.

No game or desktop app launch is needed for any of these steps. No runtime code or
installed game files are changed by these scripts.
