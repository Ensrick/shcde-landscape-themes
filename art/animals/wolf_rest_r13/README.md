# Wolf rest head direction — 2026-10-09

Current PROPOSED candidate: work/wolf_rest_r14/wolf_rest_r14.blend.
Author: “Great! could you do that but have the head looking in the direction the
feet are pointing?” R12 side rest is the preservation checkpoint, not a new
source model or replacement motion. Only4 neck/head quaternion rotation tracks
in LieDown, LyingIdle and Rise are modified. Original models, source clips,
body/paws/root curves, arrows, corpse pool and non-rest actions remain unchanged.
R12 SHA0351c14d87c1400b8eda7f0119e4b51297415956cb4a18432a9bc4eda29dbe71.

## Direction and scope

Measured actual ankle head-to-tail vectors, projected horizontally and averaged.
R12 head-to-paw angle is about60–61 degrees. Use a60-degree horizontal world
turn, distributed through Neck1/2/3/Head at15/40/70/100 percent of the total.
Keep original head elevation, limb poses and all local positions/scales. Ease
turn from0 to60 during first61 descent frames and back during first65 rise
frames. Full human-authored bear donor transitions and Quaternius standing joins
are preserved; no isolated replacement attack/locomotion clip.

The saved R12/R14 preservation audit checks every original action's native
curves; changed rest copies preserve all tracks except the4 allowed rotations.
It compares actual body/limb matrices at63 action phases and records head/paw
angle from the saved scene. Nasal, ear and other descendants must move WITH the
head: compare their original local curves, not their world matrix against the
old facing. Determine these by the actual Neck1 hierarchy, not name guessing.
Geometry/floor checks separately use the original1595 quarter-frame samples.
These checks are scoped diagnostics, not clinical neck ROM or universal
self-collision certification. Review the four actual camera views and complete
source30fps actions before approving sprites. No game installation.

## Preserved failure and process hardening

R13 was REJECTED internally before author review: quaternion sign changes gave
a sharp between-key head flip, visible at LyingIdle f95.5, and below-floor head
geometry. Exact R13 audit and previews retained under ignored work/ and Downloads;
summary and audit identity in FAILED_R13.json. R14 uses quaternion hemisphere
continuity per bone/action BEFORE keying: q and -q represent the same endpoint,
but opposite signs break LINEAR native interpolation. Never weaken floor gates.
R13 head audit also incorrectly required the Nose world pose to remain unchanged.
Its failure is a CHECK-SCOPE error, separate from the real interpolation fault.
R15 audit uses actual descendants and still protects all original local curves;
R14 audit helper is a retained unused interim recipe. No unrecorded helper edits.

## Reproduce

Restore exact private R12 source and registered original assets. Run headless
Blender5.2 tools/wolf_rest_head_r14.py -- --yaw 60.
Run tools/audit_wolf_head_r15.py, then tools/audit_wolf_rest_r1.py -- --scene
work/wolf_rest_r14/wolf_rest_r14.blend. Run the existing registered
render_animal_reviews_r2.py -- --animal wolf --scene <candidate> --clips
LieDown LyingIdle Rise. For --pilot, use a byte-identical copy in
work/wolf_rest_r14_pilot/wolf_rest_r14_pilot.blend; never mix pilot/full PNG
namespaces. Run preview_animal_reviews_r3.py for each matching output directory,
with --pilot only for the pilot directory. Reviews are copies of actual rendered
frames, with timed30fps GIFs. Sources and artwork remain private in Downloads.
Run check_wolf_head_commit_r1.py <commit> against actual committed blob hashes.

## Sources and remaining work

Existing registered/credited wolf WildMesh BY-NC4.0, bear motions WildMesh BY4.0,
and Quaternius CC0 remain the exact sources; see previous wolf_rest_r9 README,
downloads_r2/source_receipts.json and CREDITS.md. No external image/reference or
new model/map imported. Original overlay/audit recipes by Astra, public project
licence undecided. L-28 remains OPEN; deer/stag lying/rest/rise still required
next, native routing/export and author in-game acceptance remain pending.

## Observed checks

R14/R15 PASS:171 original actions checked; only the4 neck/head rotation
tracks in3 rest actions differ, original curves retained under BEFORE_R14_.
63 saved full-body phases have exactly0 matrix difference outside actual neck
descendants. Rest head/paw angle falls from60.44–61.15 to0.44–1.15 degrees;
minimum head height preserved at0.417m. Separate1595 saved quarter-frame skin
samples pass the original floor/scale/stretch limits. R13 remains failed and
untouched. No game install or author approval of this corrected head claimed.
