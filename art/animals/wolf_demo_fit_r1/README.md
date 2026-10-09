# Realistic wolf fitted to Quaternius motion

2026-10-08, **PROPOSED**. Author request: "wolf-realistic-3d-model-demo-free(1).zip try this one".
Separate offline art trial. Original CC0 wolf and installed LandscapeThemes0.4.2
are unchanged. L-28 remains open. No sprite export, runtime or game writes.

## Source and permission

WildMesh 3D, [WOLF - Realistic 3D Model (DEMO FREE)](https://sketchfab.com/3d-models/wolf-realistic-3d-model-demo-free-8840b859a566485c874a27b1731e1db8),
**CC BY-NC4.0**, verified2026-10-08 using the exact Sketchfab API UID and
download's NTFS archive UID. Credit and noncommercial restriction apply. Do not
use a cached search result claiming plain CC BY. `source_receipt.json` freezes
licence evidence and archive/member SHA256. Preserved FBX and2048px texture:
ignored `assets_src/wolf_demo_r1/`; source model/texture binaries not committed.
No source model is publicly uploaded by this round.

Demo actually contains **Wolf_Howl1–146** and **Wolf_WalkFast_F1–24**.
The advertised100+ clips belong to the full product, not this download.
Motion source is the separately verified Quaternius CC0 Ultimate Animated
Animal Pack wolf with12 complete clips. All source licences/recipes are in
`../../../docs/assets/landscape_assets.json` and both projects' CREDITS.md.

## Fitting, without replacing skin weights

Raw imports/rest inventories: ignored `work/wolf_demo_fit_r1/demo_raw.blend`,
`quaternius_raw.blend`, `inventory.json`. Demo8447verts/16262faces with UV map
and its own skinning; source Quaternius983verts. Both face−Y with Z up, verified
head versus pelvis/tail landmarks. Demo rig object scale0.012; do not apply or
discard it. Original rig/mesh/UV/weight/material data remain unchanged.

R1 failed before saving: pose-matrix setters used stale evaluated parents.
See `FAILED_R1.md`; failed helper retained. R2 uses explicit computed-parent
`Bone.convert_local_to_pose(..., invert=True)`. Transfer anatomical global
rotation deltas from source rest to target rest, then derive local basis in the
target hierarchy. Root translation ratio0.457685778; actual mapping frozen in
`retarget_r2.json`. Target's extra foreleg segment inherits source lower-leg
rotation, with its own rest offset. Tail motion compresses8 source segments
into target3, using source1/4/8. This is a local heuristic needing visual review.
Unmapped facial bones inherit their native rest offsets; no custom jaw bite is
invented. Original demo howl/walk actions and Quaternius actions are retained.

R2 had measurable floor penetration. R3 adds original-length three-bone IK,
using source foot trajectories relative to rest landmarks, preserving target
mesh/weights/rest anatomy. Bake evaluated full-body matrices into separate
actions and remove live constraints. Idle/walk/eating/attack endpoint errors
are tiny; Gallop reaches0.0354m, Death0.0542m, jumps0.1109m at donor world scale.
These latter actions are not established as production-ready. Do not hide this
behind the later floor gate.

R4 applies a separate root-only vertical contact action `GROUND_<clip>`.
Quarter-frame keys, linear interpolation; eighth-frame floor checks. Maximum
lift0.121157m in original target world scale (review scale0.594 makes0.072m).
This keeps the corpse/feet above the review floor; it does not prove planted
paws, correct reach, realistic weight transfer or perfect looping.

## Actual checks and review limits

- Original demo geometry/UV/weights/vertex groups/material names/rest matrices
  exact after reopening; original demo animation curves exact.
- All12 transferred clips sampled: **5012** eighth-frame contact checks and
  **1262** reopened half-frame geometry/deformation checks.
- Finite coordinates,8447verts/16262faces, no bone stretch (scale error below
  0.000008), minimum reopened Z0.0009999m.
- Edges longer than5mm: worst95th-percentile stretch1.162 versus gate1.5;
  localized maximum about3.97 is diagnostic, not a pass on every triangle.
  Inspect localized stretching before approval. No claim of universal anatomy.
- Frozen full Idle/Walk/Gallop/Attack/Eating/Death previews: original30fps source
  timeline, two views; four standing directions and provisional native-scale
  comparison. Ordinary GIF delays alternate30/40ms to preserve source timing.
  Review light: Cycles12samples/no denoise, Standard view, world0.75,
  Sun2.5/10° softness, orthographic elevation30°, scale0.594,512px/2.3m.
  Native comparison45.25px/m is provisional, not a game export or acceptance.
- Texture is the supplied fur image, unchanged. No image generation, geometry
  remeshing, weight transfer or manual sprite mask paint.

## Reproduce

Use headless Blender5.2 with `--background --disable-autoexec
--python-exit-code 1 -t 2 --python <helper>`. Never launch the game/desktop.
Download the exact credited source and preserve the same archive name/UID;
run `tools/wolf_demo_intake_r1.py` once in a fresh checkout. It verifies ZIP CRC,
archive identity/primary licence and source hashes, extracts only known files,
and adds credit/registry entries before import. On an already registered checkout,
restore the ignored files from the same source and verify against the receipt;
the one-shot intake intentionally refuses duplicate registry additions.

Run in order: `inspect_wolf_fit_r1.py`, `retarget_wolf_fit_r2.py`,
`contact_wolf_fit_r3.py`, `ground_wolf_fit_r4.py`, `audit_wolf_fit_r4.py`,
`render_wolf_fit_r4.py -- --pilot`, then the same renderer without `-- --pilot`,
and ordinary bundled Python `preview_wolf_fit_r4.py`.
The R1 failed helper is evidence, not a reproduction step. Sources/recipes
preflight actual bytes. LF checkout attributes preserve hashes across Windows.
Render pixel-identical GPU reproduction is not established; output hashes
identify the reviewed files, not a guarantee of a future GPU replay.

Downloads/Byzantine Wolf Demo Fit R1 contains the review and final playable
`wolf_retarget_r4.blend`. When selecting another clip, select both
`RealisticWolf_TARGET: QT_TRANSFER_<clip>` and `CONTACT_ROOT: GROUND_<clip>`;
otherwise that clip's ground correction is absent. Original demo actions should
play with CONTACT_ROOT action disabled and zero root location.

## Next

Author review of the model and locomotion first. Inspect localized edge stretch,
paw reach/sliding and final corpse/tail; add jaw adaptation only if requested.
Then review every remaining transferred clip, final scale/light/loops and
native carrier phases/ages/shadows. Source approval precedes sprite export.
This trial alone does not finish L-28 or make animal replacements installed.
## Native-only production animation scope -2026-10-08

Author: "Good, we only need animations to match what they have in-game".
The12 transferred source clips are an inventory and fitting test, **not twelve
production requirements**. Export only states/facings actually used by each
selected native carrier, including its death/corpse variants and alternate
frames. Jumps, howl, extra hit reactions or extra idles do not block release
unless the native state/frame audit establishes that they are used.

Next: finish the carrier frame chart and map its actual idle, locomotion,
combat and death/corpse states. Choose/adapt source motion to those slots;
match native cadence and facing coverage. Feeding is required only if used.
The sampled native hyena board visibly contains arrow-bearing deaths and
unarrowed collapses/blood-pool corpses; preserve those visual requirements
when their exact ranges/state selection are verified. Sampled artwork alone
does not establish the runtime frame table. Existing mapping remains
UNVERIFIED; do not manufacture a modulo route or substitute idle.

This supersedes any implication above that every donor clip needs approval
before export. Approval is still required for every **used** production action.
The author’s positive response is not recorded as approval of all12 clips or
permission to install this unfinished trial. L-28 stays open.
