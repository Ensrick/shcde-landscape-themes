# Olive darkening R5 — preview only, 2026-10-03

The author requested a much darker treatment and explicitly confirmed this is
**for the olive tree only**. Pine/cypress sheen previews remain unchanged and
uninstalled. R3 remains the installed forest art.

**Correction:** the author identified that the image labelled "younger olive"
looks partially cut down. Its growth state was not verified; that label was an
incorrect assumption from the other tree groups' frame numbering. Do not reuse
the pine lifecycle mapping for native olives without checking it independently.
Neither frame 62 nor 112 has a verified lifecycle label in this preview.

`olive_intact_darker_comparison.png` is the corrected review: Original / First
adjustment / Much darker, using only the same intact olive (frame 12) at native
pixel size. The multi-frame sheet's labels are also corrected by the script.
The new LUT
uses RGB gains **0.546 / 0.574 / 0.560**, or 70% of the previous treatment's
channel values. It is calculated directly from the original extracted pixels,
not by repeatedly grading the previous PNG. This retains its color balance and
reduces brightness substantially. Alpha and sprite size are unchanged.

Run `art/trees/research/preview_olive_darker.py` with the existing Python runtime
to reproduce. Exact inputs are in `recipe.json`; source-pixel hashes are checked
against `../foliage_r4/olive_recipe.json`. The original and first previews are
preserved. Native per-tree foliage tint variants are not simulated in this image.

Pending visual review; not installed. Any eventual runtime treatment must be
limited to Byzantine maps, preserve native animation/variant behavior, and
restore ordinary olives on Desert maps. These local reference PNGs are ignored
by Git because they contain native game pixels.
