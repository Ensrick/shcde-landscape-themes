# Landscape themes for Stronghold Crusader: Definitive Edition (companion to shcde-byzantine-mod)

**Current direction,2026-10-17:** the separate landscape consumer is named **Greek**, targeting Landscape Framework0.3.1. Its own plugin/GUID and metadata-only asset catalogue are prepared; full world-provider migration is pending a public framework capability. Existing installed content and saved IDs are preserved. See [Greek setup](docs/GREEK_FRAMEWORK_031.md). The older installation/history sections below are not the new consumer.

**Tree placement failure, 2026-10-07:** author reports ground seems working,
but new trees remain desert in0.4.1. [Tree audit](docs/engineering/L18_TREE_041_FAILURE_REVIEW.md)
reproduces native-slot versus public-API indexing. Separate0.4.2 correction is
committed at `6bf5088` ([R5 source](runtime/releases/tree_identity_r5/README.md));
**INSTALLED, author corrected-version review pending**. Existing ground/art
preserved; L-18/L-25 open. Receipt: [0.4.2](runtime/out/tree-repair-r5-installed.json).
Committed-export gates passed; only DLL/info changed,2812 art/data exact. Old unrecorded trees cannot be inferred/recolored.

**Previous installation, 2026-10-07: repair 0.4.1**, committed source `2411252`,
[receipt](runtime/out/landscape-repair-r4-installed.json). Fixes the reproduced
terrain-loader readiness failure and enables bounded diagnostics. Only DLL/info
changed; 2,812 art/data files exact. No game launch; **L-18 remains open** for
corrected-version live verification. Use `runtime/releases/diagnostic_palettes_r4/`.

**Failed baseline — L-18 open:** the author reports 0.4.0 does not work.
The preserved game log confirms terrain art failed to load. Read the
[formal audit](docs/engineering/L18_040_FAILURE_REVIEW.md) and
[closure gate](docs/engineering/L18_review_gate.json). A separate diagnostic
0.4.1 passes loader regressions and is now **installed, not accepted**.
The descriptions below state the intended implementation, not verified behavior.

**Placement architecture introduced in:** [unified palette 0.4.0](runtime/releases/mixed_palettes_r3/README.md),
superseded by the repair installation above.
One editor landscape dropdown changes future placements only. It replaces the
rejected tree-only dropdown and map-wide ground switch. Terrain, trees/objects
and available building variants can coexist on one map. Installation authority:
[0.4.0 receipt](runtime/out/unified-palettes-r3-installed.json).
The older canonical `runtime/src` is held by other work; do not install that
map-wide implementation over this release. Asset installers must retain the
per-placement routing and both palettes. Native menu art/text work is later.

The following overview is historical; the current placement rules above and
release README take precedence over its per-map description.

A per-map Mediterranean landscape reskin as a BepInEx plugin on the SHCDE Script Extender. Part of
the Byzantine project; shared rules and the backlog hierarchy are in ../shcde-byzantine-mod
(README.md, CONVENTIONS.md, TRACKING.md).

Entry, in order: [DESIGN.md](DESIGN.md) (confirmed decisions only), [runtime/READINESS.md](runtime/READINESS.md)
(what is installed, verified, unrun or failed), docs/research/ (the terrain install research) and
art/trees/README.md (tree asset provenance). Backlog: [ISSUES.md](ISSUES.md). Third-party
materials: [CREDITS.md](CREDITS.md), which the author still has to complete (ground textures and
purchased trees). Rule reminder from DESIGN.md: nothing derived from Firefly's files ships.

Known defects from the audit of 2026-10-03: 42 uncommitted entries including installed versions
0.2.0 to 0.2.4 (commit per install, CONVENTIONS.md section 4); DESIGN.md has mojibake and a
self-contradiction about reusing native frames; the 13 GB art/ folder is not ignored.

## Oak art review, 2026-10-08

Young-development R5 is **PROPOSED**, not installed: [comparison and recipe](art/kermes_oak/review/young_canopy_r5/changes.md).
Whole source-skeleton branch families and attached foliage are absent in younger
stages, with nested branching as the tree develops. No further scaling; mature
model and approved installed R3 remain unchanged. Wind R4 and slower gust timing
are review candidates; the other two source oak shapes and export/live QA remain
open under L-26. [Preservation audit](art/kermes_oak/review/young_canopy_r5/preservation_review.md).

Young standing posture R6 is a separate [review](art/kermes_oak/review/young_posture_r6/changes.md):
less curved main stem and8% shorter, keeping R5 branch development and other ages.
Updated young lifecycle must follow shape approval before export; no install.
