# Instructions for agents working in shcde-landscape-themes
2026-10-17: Framework owns the ONLY landscape dropdown. Never reinstall legacy
ThemeButton UI or add a parallel Greek selector. Read
`docs/engineering/GREEK_DUPLICATE_SELECTOR_2026-10-17.md` and
`runtime/releases/legacy_menu_retirement_r1/` before any runtime deployment.
Framework freeze work belongs to its active chat; do not modify it here.
The Greek scaffold is not the completed provider migration.


Mandatory failed-change review (author, 2026-10-07): read
`../shcde-byzantine-mod/FAILED_CHANGE_REVIEW.md` before investigating a failed
change or missed specification. Never close an issue without verified correction.
Current L-18 is **open**: failed baseline 0.4.0 rejected; read
`docs/engineering/L18_040_FAILURE_REVIEW.md`, not stale global-toggle readiness.
Latest tree failure: read `docs/engineering/L18_TREE_041_FAILURE_REVIEW.md`.
Author partly confirms ground0.4.1 but trees remain desert. R5/0.4.2 source
`6bf5088` corrects native-slot identity; INSTALLED0.4.2, receipt
`runtime/out/tree-repair-r5-installed.json`; author verification pending. Use `tools/diagnostics/install_tree_repair_r5.py` when closed, never rebuild
dirty canonical source. L-18/L-25 stay open until corrected live acceptance.
Previous diagnostic repair 0.4.1 was INSTALLED from `2411252`; installation receipt is
`runtime/out/landscape-repair-r4-installed.json`. Current source is R5; preserve the failed R4 capsule and dirty
canonical runtime/src. Acceptance gate must remain failing until corrected-version
behavior is verified and the author's in-game verdict exists.

This repository is part of the SHCDE Byzantine project. The shared rules live in the main repo:
read `../shcde-byzantine-mod/CONVENTIONS.md` (shared checkout, commits, definition of done, installs), then
`../shcde-byzantine-mod/AGENTS.md` (including the author's game-testing preference of 2026-10-03: no launching the
game or taking the desktop; the author tests and reports) and `../shcde-byzantine-mod/TRACKING.md`.
Here: start with README.md, then DESIGN.md and runtime/READINESS.md. Owner (DRAFT, see `../shcde-byzantine-mod/OWNERS.md`): Sol.
Record pending work in this repo's ISSUES.md with the main repo's columns and state words, and keep
one row for this repo in the main backlog. Third-party materials go in this repo's CREDITS.md
before use (licence verified first). Commit by pathspec with your agent trailer.

For landscape art, read `docs/ASSET_PROVENANCE.md` before importing sources.
Register models, textures and sounds with creator, exact primary source, licence
evidence/date and every source file's SHA-256; update CREDITS.md before use.
Do not use an unverified legacy download. Recover evidence yourself or produce
an original replacement within the author's scope. Use the provenance preflight
and final manifest check in `tools/check_asset_provenance.py`; R13 demonstrates
both. Register external texture maps too. Document original authoring recipes
without assuming a public art licence. No signed download URLs or personal paths
in committed records. Other asset families still follow their own release ledger.
