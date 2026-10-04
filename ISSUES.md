# Landscape themes backlog

Same columns and state words as ../shcde-byzantine-mod/ISSUES.md (open, staged, QA, accepted,
later, moot). Seeded 2026-10-04 from the audit; the owner (Sol) completes it from runtime/READINESS.md.

| ID | Issue | State and acceptance |
|---|---|---|
| L-01 | Commit the installed versions 0.2.0 to 0.2.4 and their receipts; one version and changelog entry per install | **open** (audit hygiene-05, tracking-14) |
| L-02 | CREDITS.md rows for the ground textures and the purchased trees; move the purchase files out of Downloads | **open, author input needed** (audit provenance-06) |
| L-03 | DESIGN.md: fix the mojibake and the contradiction on recoloured native and SH1 DE frames; state what ships and what stays local | **open** (audit docs-truth-12) |
| L-04 | Ignore the 13 GB art/ working folder and other generated outputs at the repo root .gitignore | **open** (audit hygiene-07) |
| L-05 | Acceptance evidence for installed terrain readable from a clone (docs/evidence/) | **open** (audit hygiene-16) |
| L-06 | Flat custom Earth: short dry brown actual grass, consistent density, irregular spread without rows | **open** — PROPOSED R7, all 152 Earth frames. Author approved spacing preview 2026-10-04: "I like it", candidate cb05f10. Preserve as visual baseline: 10 clumps instead of 16, best-of-20 random root separation, same short dry appearance. Coverage 9.03–10.18%, mean 9.51% (R6 14.07%), density CV 2.34%. Flat soil/native sizes/pivots retained. Evidence: work/custom_grass_sparse_r7/sparse_grass_comparison.png; docs/research/custom_grass_sparse_r7.md. Not installed. Earth-and-Stones, transitions and in-game acceptance remain open |
| L-07 | Harmonize green Oasis grass with Thin/Thick Scrub | **open** — 2026-10-04 R1 rejected: "too desaturated, bright green lush, but sunsoaked". PROPOSED oasis_harmony_r2: original chroma restored/strengthened, green foliage and warm highlights; 152 frames, +1.11% mean luma, +12.0% mean chroma, unchanged alpha/rect/pivot. Evidence: docs/research/oasis_harmony_r2.md, work/oasis_harmony_r2/oasis_sunsoaked_comparison.png. No installation; author review and in-game acceptance pending. |
| L-08 | Reduce cypress brightness and slightly reduce Aleppo pine brightness | **open** — 2026-10-04 in-game feedback: cypress "a bit too bright"; pines "but just by a bit". PROPOSED palette_balance_r1 lighting-only review: 12 fresh renders, two views of Pine 02/Cypress 01/03. Measured pine brightness -5.94–5.99%, cypress -14.45–14.85%; unchanged alpha/materials/scale/wind, contrast retained. Evidence and recipe: docs/research/palette_balance_r1.md; work/palette_balance_r1/. No installation; author review and full lifecycle export/in-game acceptance pending. |
