# Kermes oak R1 — PROPOSED, 2026-10-07

Complete lifecycle candidate, not author-approved FINAL art and not installed.
Review: `review/r1/`. Provisional atlas: `candidate/r1/`. Source Blender scene
is local `work/kermes_oak_r1/lifecycle.blend`; downloaded geometry is not committed.

## Source and licence

Jagobo's **Animated Oak Trees**, CC BY4.0 (not CC0):
https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e
Licence: https://creativecommons.org/licenses/by/4.0/
Primary API evidence and archive/all six source hashes are in
`docs/assets/animated_oak_intake_2026-10-07.json`; imported files and the original
project cutting recipe are registered in `docs/assets/landscape_assets.json`.
The candidate's CREDITS.txt supplies attribution and a modification notice.

This is a **stylized Kermes-oak candidate**: one upright donor tree, a compact
crown and evergreen-inspired leaf material. Generic donor oak leaf silhouettes
remain. Do not describe this as a botanically exact Kermes oak or imply that its
textures came from an AI generation.

## Reproduce from the verified download

Run from the repository root. Requires Blender5.2, Python with Pillow/numpy;
UnityPy is needed only for the read-only native contract audit. Supply Blender,
Python, the original downloaded archive and your game resources.assets paths.
All scripts fail on missing/unregistered/changed source bytes. Preserve previous
round folders before rebuilding; the material and fall finishers refuse duplicate
application. Blender must use `--python-exit-code 1` to propagate Python failures.

```powershell
python tools/intake_kermes_oak.py <animated-oak-trees.zip>
blender -b -t 2 --python-exit-code 1 --python tools/audit_kermes_oak.py
blender -b -t 2 --python-exit-code 1 --python tools/build_kermes_oak.py
blender -b -t 2 --python-exit-code 1 --python tools/finish_kermes_oak_materials.py
blender -b -t 2 --python-exit-code 1 --python tools/settle_kermes_oak_fall.py
blender -b -t 2 --python-exit-code 1 --python tools/check_kermes_oak_scene.py
python tools/audit_native_oak_contract.py <resources.assets> work/kermes_oak_r1/native_contract.json
blender -b -t 2 --python-exit-code 1 --python tools/render_kermes_oak.py
python tools/package_kermes_oak.py
python tools/check_asset_provenance.py --manifest work/kermes_oak_r1/manifest.json
```

`--pilot` after `--` on the render command makes a small test render; packaging
rejects pilot metadata. The full render produces172 four-growth-stage sheets.
The packaging recipe crops592 unique native frame/view combinations without
resampling, and checks alpha envelope, root-inclusive crop, padding and exact
atlas pixels. These are provisional review atlases, not a FINAL export.

## Geometry and animation contract

- Native date-palm semantic type2 / GM70 (`Tree_Oak` in the inherited asset names).
 148 native images per camera,4 cameras; existing tree resource logic unchanged.
- Cameras: azimuth45/135/225/315°, elevation30°, orthographic45.2596685 render
 pixels per metre, Unity sprite PPU64. Mature height6.4m; width factor.82.
 Four stage height factors.38/.60/.80/1 and width.42/.62/.82/1.
- Donor action `WindSwayAnimation`, first upright armature, excursion source
 frames0..133 sampled into25 evaluated mesh poses. Native normal wind walks
 out and back; gust traverses the same excursion faster. No synthetic limb rig.
- Standing IDs0..99; mature fall100..107 and harvest108..116; medium fall117..124
 and harvest125..128; young fall129..136 and harvest137..138; sapling fall139..144
 and stump145; withered146; stump147. Review native table data is pinned below.
- Standing topology is preserved. Only disposable cut copies weld coincident
 glTF seam vertices, bisect/cap trunks and prune disconnected leaf-card groups.
- Final fall82°. Progressive crown ground-contact deformation prevents leaves
 tunnelling underground; rooted stump remains fixed. Harvest removes canopy and
 branches progressively, then leaves cut logs and capped stumps. Four stages
 were checked through25 poses; no below-ground standing/fall geometry failures.

## Lighting and materials

Shared forest R7 lighting: Sun6.38 at rotation(40,0,-72)°, angle4°;
worldRGB(.62,.68,.78), strength1.7052; front area754 at(7,-9,12), size9;
rear116 at(-7,9,10), size10. Cycles, Standard view, lookNone, gamma1, transparent.
Review copies of the fills are light-linked per age to avoid cross-illumination.
Leaf coat.10, roughness.38, subsurface.035; donor albedo multiplied with
(.36,.56,.33) at.85 strength. Original leaf alpha/normal and bark texture maps
are retained. Scene/render recipe hashes prevent stale images being packaged.

## Review and subsequent installation

Review the growth board, both wind view pairs, gust, felling and harvesting GIFs.
GIF durations are illustrative: actual game timing, shadow projection, camera
rotation, native ghost, spreading, save/load, deletion/replanting and woodcutter
states still require author testing. The complete scene is available locally for
3D corrections before freezing. Do not claim live-game acceptance from compile
or offline checks.

The source snapshot `runtime/releases/mixed_palettes_r1/` implements tree-only
persistent palettes. Desert date palms remain native, Mediterranean type2 uses
this oak. Source/review state and the exact remaining plan are documented in
`docs/research/mixed_palettes_r1.md`. The installed0.2.7 and pending GroundR8
were preserved. Before FINAL/install, record the author's review verdict against
this scene hash, following the shared `art/ART_PROCESS.md` review gate.


## Standing wind replacement R4 (2026-10-08)

The donor-wind description above is historical installed art. The author now
requests our forest-style wind and all three source shapes. New wind-only
PROPOSED review: `review/wind_r4/changes.md`, `review/wind_r4/review.json`;
author verdict pending. CURRENT.json distinguishes that candidate from the
installed R3 lifecycle and actual0.4.2 receipt. L-26 remains open for the other
two complete variants and their runtime loading/selection.

Reproduce from the repository root using headless Blender5.2 with
`--background --disable-autoexec --python-exit-code 1 -t 2`:

1. `--python tools/oak_forest_wind_r4.py -- build`
2. `--python tools/oak_forest_wind_r4.py -- check` (stop on any failure)
3. `--python tools/render_oak_wind_r4.py` (one render process)
4. Run bundled Python `tools/preview_oak_wind_r4.py`.

Review normal/gust four-facing GIFs, all-growth GIF and25-pose board. The
render recipe separates pilot/full caches. Frozen forest recipe/native tables
are included so uncommitted historical tree files are not required. Registered
Jagobo source and original recipe hashes must pass before work. This workflow
creates a preview, not native export or install. Production release still
requires author approval and a versioned committed-source installer.
