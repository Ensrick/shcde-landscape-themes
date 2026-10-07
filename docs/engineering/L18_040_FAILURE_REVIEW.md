# L-18: failed landscape placement release 0.4.0

**OPEN; author rejected installed behavior, 2026-10-07.** Reviewer: Astra (Codex).
No issue closure, game launch, desktop control or installation in this review.
Follow `../../../shcde-byzantine-mod/FAILED_CHANGE_REVIEW.md` on every failed change.

**Deployment follow-up, 2026-10-07:** author now requests “Ok, get it installed
and try to fix”. This explicitly authorizes the narrow diagnostic repair despite
pending live proof. Frozen review results below describe the uninstalled review
checkpoint. The new committed-export installer gates the actual deployment;
`runtime/out/landscape-repair-r4-installed.json`, once present, is installation
authority. No new native sites/layouts, no art changes or game launch. General
release blockers and every live acceptance condition remain open; this limited
installation authorization is not verification or issue closure.

**Installer preflight review:** first committed-export attempt from `265f8b1`
failed the real-issue closure-gate test because its JSON fixture was not in
`EXPORT_PATHS`. This is an installer dependency-closure defect, not a new game
result. No installation phase or game-file writes occurred. Preserve that
attempt under ignored `work/landscape_repair_r4/20261007-233851Z/`.
Correction: include the exact fixture in the committed archive and add an
export-dependency regression; installation must still pass the complete export
runner. This self-review does not close L-18 or its original live failure.

**Actual installation:** 0.4.1 INSTALLED from `2411252236727187d2810a9121408e49bf52947f`
on 2026-10-07; distinct receipt `runtime/out/landscape-repair-r4-installed.json`.
All nine suites ran from the committed export with expected RED/green outcomes;
22 shipped-native cell cases passed. Only DLL/info changed, 2,812 art/data files
exact, zero concurrent other-plugin fingerprint changes. Prior two leaves backed
up at `backups/landscape-repair-20261007-234012Z/plugins/LandscapeThemes`.
Runtime inputs match the reviewed R4 sources; no game launched. The historical
uninstalled candidate sections below describe the review checkpoint, superseded
for installation state by this paragraph and receipt. No live acceptance claimed.

Post-install collector now correlates the observed plugin version with the
receipt. A preserved failed0.4.0 log is evidence of that failed session, never a
new0.4.1 failure. Four additional collector regressions cover version extraction,
stale errors, absent version and independent installed hash failures (14 total).
The installation receipt preserves the actual ten-case collector suite run at
source2411252; this read-only tool hardening does not change installed DLL bytes.

## Baseline and evidence

- Failed source: `a5d32c987b2bc637f8c26225c7e0023e188d791b`, frozen
  `runtime/releases/mixed_palettes_r3/`; installed version 0.4.0.
- Installation receipt: `runtime/out/unified-palettes-r3-installed.json`.
  Read-only recollection on 2026-10-07 verifies **all 2,814 receipt-covered leaves**;
  zero mismatches. An unintended installation difference is not supported by this
  evidence. Other plugins may affect behavior; their operation is not verified.
- Current BepInEx log was copied before further tests. Full raw evidence stays
  private under ignored `work/landscape_incident_r4/live-evidence/`; portable
  hashes, selected exact lines and results are in `L18_evidence.json`.
- Log: plugin starts, selections Desert/Byzantine are received; **912 missing
  stock macro sprites**, followed by `Missing native terrain 2/1`. Tree and olive
  art subsequently load. There are no placement-scope/render counters in 0.4.0,
  so these logs cannot show whether terrain recording or tree identity worked.
- Author: “The changes do not work.” No more specific successful scenario is
  inferred from that report. All acceptance cases remain pending.

## Requirements and acceptance matrix

The 2026-10-07 placement instructions supersede the old whole-map design.
One landscape dropdown selects **future placements**. It must not restyle any
existing terrain, object or building. No separate tree selector. Later native
menu text/art adaptation is separate, per author. Preserve current art and
native mechanics. Desert and Byzantine content must coexist on the same map.

| Requirement | Evidence available | Required verification; current result |
|---|---|---|
| One placement dropdown, editor only | code plus live selection log | visible editor/other-mode behavior; pending |
| Selection alone changes no placed content | 28 pure metadata/playback tests | unchanged terrain/tree/building pixels and records across toggles; pending |
| Each accepted terrain stroke records only intended cells | 22 prior native-kernel cases; code audit | live managed/native callback scope, mirrors, same-type repaint and cleanup; pending |
| Ground variants visibly mix | loader failure observed and reproduced | actual sprite mappings/draw/cache invalidation; **failed** in 0.4.0 |
| Native palms and Greek oak coexist | frozen tree art and identity code | ghost, planted identity, growth, fall, harvest and direction/rotation; pending |
| Existing supported building variants coexist | per-origin records and GM7 mappings | placement, multi-tile footprint, deletion/rebuild; pending |
| No mechanic changes | rendering-only intent, original calls retained | fertility, placement rejection, resources and stock controls; pending |
| Styles persist | pure serialization round-trip | map save/reload, save-game reload and Skirmish; pending |
| Map A cannot contaminate map B | reset/load code | old/new maps with/without metadata, load failure; pending |
| Mixed transitions and elevation render correctly | per-cell resolver code | slopes, chevrons, marsh edges, neighbours and rotation; pending |

Supported art is limited to the shipped catalogue; this is not proof that every
arbitrary object/building has a Byzantine variant. Clipboard/mass-edit/undo
metadata integration remains unresolved. Generic future GUI adaptation is not
claimed implemented.

## Formal code audit

Locations below are in frozen R3 `src/` unless marked candidate R4. Findings are
ranked separately from confidence in causing the reported live failure.

| Finding | Severity, evidence and cause confidence | Correction/status and remaining gap |
|---|---|---|
| F1: terrain art checks loader existence, not `spritesLoaded`; missing lookups set permanent `loadFailed` | Critical. `ThemeArt.TryLoad/Build`; actual loader's `SpriteLoad` is a coroutine and sets the flag after filling arrays. Offline actual production code fails before readiness and never recovers. Live log ordering strongly supports this cause, but 0.4.0 did not log the readiness flag, so live causality is not conclusively measured. | R4 waits without doing lookups or poisoning state; two regression cases pass. Confirm waiting→loaded in actual game. |
| F2: ground/building load is not atomic | High. `ThemeArt.TryLoad` publishes macro maps before `Terrain.Append`/`Buildings.Append`; failure leaves private maps/assets despite terminal state. Injected absent terrain, source geometry error and bad image reproduce it. | R4 clears all maps and releases owned generated assets on failure; production-source regressions pass. Unity's actual destruction/lifetime is not emulated. |
| F3: incomplete macro package silently accepted | High. `Build` skips bad frames and succeeds with any surviving subset. Regression proves missing frame does not reject package. | R4 requires full listed coverage and logs precise failure. Verify the full catalogue exists after actual readiness; no fallback silently treated as complete. |
| F4: packing checks only first rectangle width | High. `Build` never validates subsequent width or any height, allowing rescaled assets. Boundary-injected last-frame shrink reproduces it. | R4 verifies every rectangle's width/height and uses unscaled per-frame fallback. Real PNG/GPU packing still needs live verification. |
| F5: “ready” emitted before art loads | High diagnostic defect; proven by the failing log and unconditional `ThemePlugin.Start` message. Earlier 28+16+22 checks never executed art readiness. | R4 emits `hooks_installed`, independent art state, bounded snapshots and stage counters. Hook installation is explicitly not feature acceptance. |
| F6: partial startup cleanup/ownership not transactional | High latent risk. `PlacementPalettes` publishes Current/registers save handler before all hooks/subscriptions succeed; outer Start catch does not remove earlier registrations. Not the observed session's startup failure, since it reached hooks-ready. | **Open deployment blocker**. Audit SE unregister/ownership semantics and inject hook-registration failure before a general production release. This diagnostic candidate does not claim to fix it. |
| F7: native observer / MonoMod interception unproven in process | High verification gap. Metadata and kernel emulation do not prove installed callbacks enter the managed brush scope, forward once, or capture all stroke/mirror cells. | R4 counts brush enter, refresh/zero callbacks, accepted records, missing scope and invalid coordinates. Production live trace and full brush integration tests still required. |
| F8: cache invalidation and building-event order untested | High verification gap. Ground dirty queue refreshes 3×3 after records; building post-spawn records do not explicitly queue footprint repaint. `ThemeApplier.Apply` excludes construction-image-only changes from its changed result. No evidence proves resulting pixels after those event orders. | **Open**. Instrument dirty drain/change and resolve outcomes; reproduce building placement/demolition and construction-only refresh before changing code. |
| F9: persistence/growth/mode boundaries untested | High integration gap. Managed archive/engine wrappers and native events are not exercised by pure `PaletteMap` tests. | R4 logs metadata save/load/failure and map epochs; live cross-map/load/growth/rotation matrix remains required. |
| F10: global specifications could drift | High process defect. README claimed current mixed capabilities while live QA was pending; old design/READINESS describe global switches and stale installation. | Root README/AGENTS now route to this failure record, frozen source and receipt. Main L-00 and companion L-18 remain open. Old unowned documents are preserved as historical, not installation/acceptance authority. |
| F11: multiple test executables shared intermediate apphost files | High test-infrastructure defect. During review, a diagnostic run executed the art suite, and a palette run executed Bindings without arguments. Exit status alone could have misreported a pass. This does not prove that every historical test result was wrong. | New projects isolate intermediates/outputs; runner isolates frozen projects with SDK artifact paths and checks each expected executable's result marker. Complete isolated rerun passes. |

No evidence supports blaming the author, GPU, downloads, asset corruption or
the guarded observer's installation for F1. Those alternatives are not ruled
out for separate symptoms. Do not claim that correcting F1 alone fixes L-18.

## Tests and their limits

`tests/landscape_failure/ArtLifecycle.csproj` directly compiles production
`ThemeArt.cs` and `TerrainArt.cs`. Ten behavioral cases use controlled Unity
boundary doubles and temporary dimension fixtures. The **same** tests give
R3 **3 pass / 7 fail**, R4 **10 pass / 0 fail**. They cover premature readiness,
retry, absent loader, truly missing stock, partial publication, incomplete macro
coverage, atlas scaling, source geometry, cache/pivots and corrupt image failure.
The doubles do not decode real PNGs, implement Unity memory destruction, run
native hooks, Noesis, saves, or a GPU. This is a loader regression, not end-to-end
game acceptance. Mock-only results cannot establish renderer correctness.

Seven tests exercise actual diagnostic aggregation, disabled counters, bounded
frequency, parallel totals, overflow and sink failure. Ten Python tests verify
log classification, session boundaries, redaction, hash mismatches and path
containment. Six closure-gate tests reject incomplete acceptance records, dropped
requirements, mismatched installation/evidence and outstanding blockers. Prior
28 pure cases and 16 installed-SE metadata bindings pass in isolated outputs.
The diagnostic plugin builds with zero warnings/errors against installed
references. Prior 22 emulated kernel cases remain narrowly relevant to native
cell acceptance, not proof of live interception. No new performance claim.

## Candidate state and diagnostics

`runtime/releases/diagnostic_palettes_r4/`: **PROPOSED 0.4.1; NOT INSTALLED**.
Derived from exact R3 commit. Only loader hardening and diagnostic changes;
no art or native game data changed. The installed game remains failed 0.4.0.
The capsule does not include an installer or a blanket deployment approval.

Diagnostics emit `LPD session=… seq=… stage=… state=…` into normal BepInEx
logging. Health events remain even if `[Diagnostics] Enabled=false`; counters
are switchable. Aggregate snapshots are at most once per five seconds and only
when state/counters change. No input, frame-by-frame output or private map paths.
Counters are cumulative **per process session**, not per map; use epochs and
differences around actions. Aggregate counts show where evidence stops, not
which visual assertion succeeded. Native originals are unchanged and still
forwarded; logging failure is contained. Cost of locks on render/native callback
paths remains to be measured before release.

| Evidence | Interpretation |
|---|---|
| `art waiting_sprites → loading → loaded` | loader got past readiness; missing final state/error means stop |
| `selection` increases, `brush_enter` does not after a terrain stroke | selector works; brush interception/mode guard needs inspection |
| brush count grows; no scoped record | inspect `native_refresh/native_zero`, `terrain_no_scope/terrain_bad_coordinate`; native trace needed |
| `record_ground` grows, `resolve_art_unavailable` grows | records exist but art unavailable; do not blame selection |
| art loaded, `resolve_no_mapping` grows | native frame catalogue/routing gap |
| themed resolve grows but visible sprite unchanged | renderer/cache pipeline needs live inspection |
| metadata save/load count differs on untouched map | persistence/lifecycle defect; keep issue open |

## Executable commands

Run from landscape repo; substitute actual paths. These commands are read-only
with respect to the game. Output directories must be new to preserve evidence.

```powershell
python tools/diagnostics/collect_landscape_incident.py --game <game-dir> --receipt runtime/out/unified-palettes-r3-installed.json --out work/incident-new
python tools/diagnostics/run_landscape_regressions.py --game <game-dir> --out work/regressions-new
python tools/diagnostics/check_landscape_acceptance.py
```

Collector: exit 2 = detected failure, 3 = evidence incomplete; it **never**
certifies live acceptance. Runner expects R3 to fail the specified regressions
and stops on any unexpected result. Acceptance gate deliberately fails while
the requirement matrix or author verdict is unresolved. Issue closure must cite
actual corrected installed source/version and evidence for every matrix row.
