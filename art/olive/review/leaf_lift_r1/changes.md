# Olive leaf brightness R1 — PROPOSED, 2026-10-08

Author: “the olive tree might be a tad dark, but only on the leaves.”

Baseline read from the actual installed LandscapeThemes olive atlas, SHA-256
`cb337d00df54f29adba8c4f56181aa2b7f5b0218924e153a3d6cfe58b86c0927`.
Native foliage mask is `treeSprites_m`, 1024×2048, resolved through the native
Foliage material's `_TeamMask` pointer, not an array-position guess. Native
olive bank has 148 frames on the 4096×8192 `treeSprites` atlas.

Deterministic recipe: native monochrome mask regions distinguish foliage from
black trunk and blue atlas background. Upsample mask bilinearly at original
atlas UVs; increase leaf RGB by up to 8%, weighted by that mask. Restrict edits
to opaque-enough pixels inside original olive sprite rectangles. No green-colour
heuristic, geometry change, animation change or generative repaint.

Checks pass: 148 frames, 1,362,437 changed RGB pixels; original alpha exact,
all pixels outside the selected foliage mask exact, and installed file hash
unchanged. Candidate PNG SHA-256:
`47a0ad91b9340aed0ef4a491556144e097f209e2d8825ac757275c4c1b6e96b6`.
Recipe/provenance preflight passed before processing. Exact native container,
mask and output hashes plus all rectangles are in local `checks.json`.

Run `tools/preview_olive_leaf_lift_r1.py --game <Crusader DE installation>`.
The installed baseline hash is a deliberate guard: audit a changed install
before refining it, do not blindly remove the guard. Outputs live in ignored
`work/olive_leaf_lift_r1/`, with a review copy in Downloads/Byzantine Olive
Leaf Lift R1. Firefly native pixels are not committed. The comparison is a
native-scale solid-background alpha composite, not a live shader simulation;
the game's foliage palette varies. Frames 62 and 112 are cut/harvest states,
not “young” olives. Review and actual installation/live acceptance remain pending.

Viewer lesson: transparent BC7 RGB can show unrelated sprite fragments if a
viewer mishandles alpha. Solid-background composition resolves it; do not
alter source alpha or repaint native textures to “fix” that display artefact.
