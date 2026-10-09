# Deer/stag fitting R1 and stag corpse R2

2026-10-08, PROPOSED; L-28 OPEN. First complete-motion review, no installation.
Same WildMesh demo body in two scenes: antlerless deer (not a separately modeled
female) and stag with the largest original rack. Original smaller rack unused.

WildMesh 3D: https://sketchfab.com/3d-models/3997d669818c4e0d8c8bcafb0a1ae2ee,
CC BY-NC4.0. Exact archive, three source-file hashes and primary API evidence in
../downloads_r2/source_receipts.json. The demo has2 clips, not the advertised
full-product100+. Motion donors are verified Quaternius CC0 Deer/Stag FBXs.
No public source binaries; credits in both repositories before import.

Original6616 vertices/13048 faces, UVs, weights, vertex groups, rest matrices,
materials and original Idle/WalkFast curves protected. Preserve rig scale0.012.
retarget_deer_fit_r1.py maps rest-relative complete-body rotation and root
travel, solves four original-length hoof chains and bakes bounded vertical
contact corrections. Hidden source rigs/actions retained. No mesh remeshing,
new weights, fingers, texture generation or manually painted sprite masks.

Nine donor clips adapted; seven fully rendered for this review: Idle, Idle_2,
Idle_Headlow, Walk, Gallop, Eating, Death. Headbutt/Kick are optional trials,
not export-ready necessities. Antlerless deer scene work/deer_demo_fit_r1/
deer_fit_r1.blend. Corrected stag work/stag_corpse_r2/stag_corpse_r2.blend;
do not promote the earlier stag_fit_r1.blend death. See FAILED_STAG_CONTACT_R1.md:
body-only floor checks missed rack penetration. finish_animal_corpses_r1.py
--animal stag preserves the body fall and uses the complete neck chain with
minimum sampled bounded adjustment; rack clears floor without a corpse lift.

Actual reports and limitations are in ../review_r2/review_receipt.json.
Original-source native deformation reference must use POSE, not raw REST.
Localized shoulder/hip stretch, IK reach, hoof sliding, joins, cadence and author
review are separate gates. No whole-mesh quality certification from floor PASS.
Deer/stag arrow deaths, resting/stand-up transitions, juvenile/age variants,
blood pools and native phase mapping still need work. Stag ears are inherited
from the donor's static rest where that source has no separate ear animation.

Playback: select RealisticDeer_TARGET:QT_TRANSFER_<clip> plus
CONTACT_ROOT:GROUND_<clip>, with source rig hidden and appropriate antler
visibility. Reset CONTACT_ROOT to zero and disable its action for native demo
clips. Full previews use 30fps source timing; Death GIF adds a preview-only
one-second corpse hold. This does not add hold keys to the scene.

Reproduce: restore registered sources; run animal_download_intake_r2.py,
inspect_animal_sources_r2.py, retarget_deer_fit_r1.py, then
finish_animal_corpses_r1.py -- --animal stag. Use audit_animal_fit_r3.py for
reopened source-preservation and half-frame diagnostics, and
render_animal_reviews_r2.py -- --animal deer|stag --scene <scene> --clips
Idle Idle_2 Idle_Headlow Walk Gallop Eating Death. Ordinary Python:
preview_animal_reviews_r3.py <render-directory>. All Blender commands are
headless --disable-autoexec --python-exit-code1 -t2. Helpers are byte-frozen
and preflight provenance. Pixel-identical GPU replay is not established.
