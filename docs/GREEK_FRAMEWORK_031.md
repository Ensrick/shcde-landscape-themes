# Greek landscape and Framework0.3.1

**Author rejected the scaffold-only result on2026-10-17. Full migration is OPEN.**
Do not treat the consumer build below as a working Greek landscape. The installed
legacy menu is being retired separately as0.4.2.1; Framework must be the only
selector. See `docs/engineering/GREEK_DUPLICATE_SELECTOR_2026-10-17.md` and
`runtime/releases/legacy_menu_retirement_r1/` for actual deployment state.
The Framework owner is investigating a freeze; do not compete with that work.

Confirmed2026-10-17: the former Byzantine landscape becomes a **separate Greek
plugin** consuming the author's general Landscape Framework. Target “3.1” is
the currently installed **0.3.1**, verified against its plugin metadata/source.
The land's name is Greek; Byzantine military units retain their own identity.

## Consumer setup

| Field | Value |
|---|---|
| Display name | Greek |
| Assembly | GreekLandscape.dll |
| Plugin GUID | Ensrick.GreekLandscape |
| Stable landscape ID | ensrick:greek |
| Initial consumer version | 0.1.0 |
| Dependency | Ensrick.LandscapeFramework >=0.3.1 |
| Existing art | Preserve current Mediterranean/Greek ground, transition, height, rock and tree sources |
| Historic identifier | byzantine; retain saved values pending explicit migration |

Source and definition: `runtime/greek_landscape/`. The plugin references the
installed framework's **public** `LandscapeFrameworkApi.TryRegisterEditorPack`.
It has no native hooks, world render routing, replacement dropdown or private
framework access. Menu preview is opt-in and requires a verified Greek
`landscape.json`; it never treats menu registration as working painting.

`tools/prepare_greek_landscape.py` hashes an existing local theme into a compact
metadata-only inventory. It neither changes nor duplicates artwork. Buildings
are identified as a separate migration; animals already have their own runtime
and will need their placement-selection bridge migrated separately. No existing
source licence, visual approval or unresolved art restriction is changed.

## Exact framework gap

Framework source checkpoint `1cefa30` has generic pure registries but a
European-specific game adapter. In `WorldPlacement`, Enter, Supports, RouteTile,
DrawGhost and RouteObject select `sh1de:european`. `EuropeanWorldArt` reads the
SH1 local content service and validates fixed European frame families. Public
`TryRegisterEditorPack` adds presentation only, explicitly documented that way.
Changing a JSON label or registering Greek through that method cannot make
Greek ground or trees paint correctly. Do not reuse the European ID for Greek.

The framework integration needs a public, owned landscape-provider contract:

1. Register Greek ID/label, exact supported native commands and verified local
   resources on the Unity startup thread. Return a capability result and an
   owned lifetime handle; reject duplicates and unavailable/partial coverage.
2. Route accepted placement, stored per-cell/per-object IDs, terrain/transition/
   elevation frames, tree variants/age/wind/fall/harvest and cursor previews
   through that registered ID. The framework remains the sole generic hook,
   dropdown and persistent-identity owner.
3. Allow original cropped-atlas resources with exact native geometry and pivot;
   don't force our packed tree atlases into per-frame file copies. Preserve
   same native frame/alternate/rotation semantics.
4. Make native/Crusader, European and Greek coexist. Selection changes only
   future placement. Disabled/missing packs retain saved identity and report
   missing resources; they must not silently render Greek as European.
5. Expose supported selection/accepted-placement notifications so the separate
   animal companion can replace its old LandscapeThemes reflection bridge.

These are **requested capabilities, not existing0.3.1 method names**. This
consumer setup leaves framework source and installation untouched so the
framework's owning chat can implement its contract without competing changes.

## Migration and verification

The legacy `LandscapeThemes` plugin and `LandscapeAnimals` currently coexist
with the new framework. Do not simply rename/delete their assemblies or change
the old `byzantine` stored IDs; animal consumers still depend on them and saved
maps have their old metadata. Before enabling world providers, plan a versioned,
explicit metadata migration and a single-owner handover of old hooks/menus.
Preserve legacy metadata bytes and mixed-map identities. No migration or
replacement installation is part of the setup candidate.

Required checks: build against installed0.3.1; actual consumer registration
contracts; native/European/Greek mixed painting; every mapped edge/elevation and
tree lifecycle state; save/reload and editor re-entry; missing/duplicate pack;
legacy saves; animal bridge and competing-writer handover. GUI/appearance review
belongs to the author. The setup build is not in-game acceptance.

No render, art review, game launch, desktop automation, dependency update or
live installation is needed to prepare this consumer.
