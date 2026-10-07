# Landscape themes for Stronghold Crusader: Definitive Edition (companion to shcde-byzantine-mod)

**2026-10-07 FAILURE — L-18 open:** the author reports installed 0.4.0 does not
work. The preserved game log confirms terrain art failed to load. Read the
[formal audit](docs/engineering/L18_040_FAILURE_REVIEW.md) and
[closure gate](docs/engineering/L18_review_gate.json). A separate diagnostic
0.4.1 candidate passes loader regressions but is **not installed or accepted**.
The descriptions below state the intended implementation, not verified behavior.

**Current placement implementation:** [unified palette 0.4.0](runtime/releases/mixed_palettes_r3/README.md).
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
