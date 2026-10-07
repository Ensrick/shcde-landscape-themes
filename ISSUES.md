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
| L-06 | Flat custom Earth: short dry brown actual grass, consistent density, irregular spread without rows | **open** — Original spacing preview approved 2026-10-04: "I like it", cb05f10, all 152 Earth frames; preserve work/custom_grass_sparse_r7/ unchanged. New PROPOSED grass_gradient_r7 follows approved Oasis style: 64 Earth macro frames, clean flat soil matching previous soil colour, brown grass palette from previous vegetation, average 2 taller sharp clumps/tile (1–4), 10.58% added alpha area; periodic roots across edges, no cropped foliage, exact anchors. Evidence: docs/research/grass_gradient_r7.md, work/grass_gradient_r7/grass_density_gradient.png. Not installed. Author review of new alternative, remaining frames, Earth-and-Stones, transitions and in-game acceptance open |
| L-07 | Harmonize green Oasis grass with Thin/Thick Scrub | **open** — 2026-10-04: R2 is better but author wants "a bit more yellowed". PROPOSED oasis_harmony_r3: warmer yellow-green, retained rich colour and warm highlights; 152 frames, +1.09% mean luma vs original, unchanged alpha/rect/pivot. Evidence: docs/research/grass_additions_r2.md, work/grass_additions_r2/yellow_green_blades_comparison.png. No installation; author review and in-game acceptance pending. |
| L-08 | Reduce cypress brightness and slightly reduce Aleppo pine brightness | **open** — Tree previews approved 2026-10-04: "The trees are good too", candidate 7cae16d. Preserve palette_balance_r1 lighting: 12 fresh renders, two views of Pine 02/Cypress 01/03; pine brightness -5.94–5.99%, cypress -14.45–14.85%, alpha/materials/scale/wind unchanged, contrast retained. Evidence and recipe: docs/research/palette_balance_r1.md; work/palette_balance_r1/. No installation; full lifecycle export and in-game acceptance pending. |
| L-09 | Sparse supplied grass and groundcovers on Oasis/Thin/Thick grass, matching each palette | **open** — Oasis R6 preview approved 2026-10-04: "Ok! This is good", d22e577; preserve six-clump average and sharp pixels. New PROPOSED grass_gradient_r7: 192 dry macro frames; Thick/Thin/Earth average 4/3/2 clumps, added alpha area 20.07/15.31/10.58% versus Oasis 29.32%; local shader palettes, same height/sharpness, continuous cross-tile periodic roots, no canvas cropping, base/anchors verified. Earth has no flat leaf patch; original checkpoints retained. Evidence: docs/research/grass_gradient_r7.md, work/grass_gradient_r7/grass_density_gradient.png and dry_grass_before_after.png. No installation; dry-variant author review, remaining frames, transitions, metadata packaging and in-game acceptance pending. |
| L-10 | Grassier default ground blending with accepted dry grasses; replace sandy appearance | **moot** — Mixture candidate superseded2026-10-05 by author's clean bare-Dirt Earth restart L-12. Earlier candidates preserved as reference; not installed. |
| L-11 | Remove raised rocky mound/single tile variants | **open** — Prior comparison withdrawn2026-10-05: it confused terrain categories and showed installed Driven Sand replacement as proposed. Verify the correct rocky target before any future fix; no rock changes installed. |
| L-12 | New default Earth from downloaded Dirt4K blend; flat and sun-soaked, no grass | **staged** — R5 bare-soil material appearance approved2026-10-06: author "Excellent", candidate1a2881d, work/dirt_sunny_r5/. Original source maps,4m scale, flat geometry and light sharpening preserved. Native tile joins/transitions and export remain pending; not installed or accepted in-game. Grass palette/density under discussion; houses paused. docs/PBR_GROUND_WORKFLOW.md and docs/research/dirt_sunny_r5.md; prior rounds retained. |
| L-13 | Shared sunny soil with revised grass coverage and warm-green palette | **staged** — PROPOSED R10,2026-10-06: author requests distribution between R8 spread and R9 patches. Equal normalized patch/uniform density mix keeps R8 plant size/shaders/soil/light; measured30.14/59.91% cover. Earth/Oasis images byte-identical to R8 (0.016/90.12%). Source/protection/height/shader/control/coverage checks pass; local cover variation lies between R8/R9 for both families. Three-column native comparison and source closeups inspected. Author distribution review pending; optional sharpening unchosen, no native tile export/install. Prior rounds retained. docs/research/mediterranean_grass_r10.md. |

### Resume audit supplement — 2026-10-05 (Astra)

The earlier "not installed" wording in L-06/L-07/L-09 predates the pause
installation and is superseded by runtime/art-installed-2026-10-05.json:
installed base Earth152, Oasis palette152 and256 grass macro frames.
Thin/Thick appearance is now author-approved ("The other two grasses look good").
Oasis plants remain QA/open: only64/152 frames were covered in the installed
package. New88-frame coverage is rendered and checked, PROPOSED, not installed.
Keep its appearance change separate from the grassier-default L-10 candidate.
