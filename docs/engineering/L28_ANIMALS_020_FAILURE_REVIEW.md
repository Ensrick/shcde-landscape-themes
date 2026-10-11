# L-28 animal startup failure — 2026-10-11

Author report: **“Didn't work”**; clarification: **“Fresh placements stayed vanilla”**. Status: FAILED live review of installed0.2.0;
L-28 remains open. Historical installation receipts are unchanged.

Investigator: Astra (ChatGPT Codex). Scope: animal plugin startup only. No game
launch, desktop input, new art, boar behavior, troop or landscape plugin changes.

## Frozen baseline and evidence

Source e0696b2b388458b932da310dc76cf8c1317d0c75, frozen animals_r2 release.
Installed DLL SHA2567852380fc183cb8c3255ae1a0324550c97c1b91bddca4b4e6e7ab56fb9261189.
Receipt: main runtime/abi/receipts/20261011-130521.json.
Local snapshot: work/animal_failure_r3/20261011-184143Z/capture.json and copied log/config/journal.
Collected18:41:43UTC; log unchanged during collection. Log SHA256
2e33d5406dc76ebae57e0edfd6ff6a141e87b3b4a5a8941e633c31647cdc4e7b.
Enabled=true; SE2.14.1 hash b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780;
LandscapeThemes0.4.2 hash a944c7c400c04d14f1bd95138f29158351c27502e1c6a0bf187a7a4099c5d017.
Session ends application quitting13:40:51CDT. No running game was found.

## Acceptance contract

| Trigger | Required result | Verification |
|---|---|---|
| Startup destroys plugin Unity shell | Independent persistent driver and library subscription survive | Production-source lifecycle regression; live pending |
| Delayed native library or palette | Wait safely, initialize exactly once after both ready | Controlled-boundary startup tests; live pending |
| Byzantine future placement | Gazelle produces deer/stag, Hyena wolf, Lion bear | Existing kernel/bindings plus author live review pending |
| Desert placement or earlier placed animal | Retain saved per-instance style, no global reskin | Existing identity/persistence tests; mixed-map live pending |
| Save/load, offspring, recycled identity | Preserve validated identity without leakage | Existing kernel; native callbacks live pending |
| Disabled/incompatible dependency or startup failure | Native behavior retained; bounded reason logged | Lifecycle negative cases and pinned bindings |
| Shutdown | Cleanup exactly once from persistent owner, no hot-reload promise | Lifecycle regression; Unity dispatch live pending |
| Install | Preserve atlas/config/other-plugin hashes; backed-up versioned upgrade | Guarded receipt and whole native ABI gate |

## Findings

**P1: transient-shell cleanup kills the persistent runtime.** animals_r2/src/AnimalPlugin.cs
OnDestroy unsubscribes LibraryLoaded, clears nativeReady, disposes runtime and
destroys the separate driver. Installed LandscapeThemes uses static process-held
ownership specifically because the game destroys plugin objects at startup.
The failed log has ANIMALS_SUBSCRIBED but no WAIT/READY/PLACE/DRAW events, while
LandscapeThemes placements work. Code defect is directly reproducible; this is
a strong explanation for the live no-op, not yet a traced live shell destruction.
Fix ownership, not graphics/native offsets. Tests previously covered records and
installed signatures, not the production plugin lifecycle.

**P2: missing lifecycle observability.** Subscription alone did not prove the
driver ran or the native callback arrived. Add bounded driver/callback/shell/
shutdown events; retain existing bounded placement/output observations.

Complete path audit: dependency hash gate precedes host allocation; library
callback only flips a flag; Unity driver polls palette readiness then constructs
AnimalRuntime. That runtime installs managed placement/draw/load hooks, records
native creation identity, validates per-instance palette, selects exact frame
keys and forwards native draws first. Save schema, offspring policy and balance
scan are unchanged by this incident correction. Art/table hashes and original
native signatures remain pinned. The earliest plausible broken stage is owner
lifetime, before hook construction. Native behavior and live coexistence still
need author evidence; no additional native-write changes are authorized here.

## Reproduction, candidate and deployment

Reproduced RED using actual frozen R2 OnDestroy/Driver.Update with a seeded
post-subscription state: ANIMAL_LIFECYCLE_FAILED
TRANSIENT_SHELL_DESTROYED_PERSISTENT_DRIVER (nonzero exit).
Candidate actual-source21 lifecycle checks GREEN; production build zero warnings/errors.
Candidate actual Awake is exercised using controlled BepInEx/Unity/native-ready/
palette/runtime-construction boundaries. The binary verifier is an explicit
fixture only in tests; production SHA/version check is unchanged with no bypass.
Read runtime/releases/animals_r3/AUDIT.md for complete coverage limits.

Independent boar_native_audit agent read the actual candidate and tests on
2026-10-11: no blocking lifecycle correction defect; no claim of live proof.
Astra then reviewed complete startup->ownership->hook runtime->draw->save->cleanup
path against ENGINEERING_REVIEW. Native runtime copied only for version log;
a deployment source guard rejects any other change. Persistent shutdown is
idempotent, callbacks cannot construct runtime, original draw forwarding and
frozen identity/save/kernel remain unchanged. Existing native-write and AI/live
limitations remain as declared in R2; no new native writes are introduced.

New diagnostics are bounded one-time startup/wait/shutdown messages; no per-frame
I/O is added except the retained, optional/capped old TraceFrames observations.
ANIMALS_SHELL_DESTROYED now proves whether that suspected live stage occurred;
DRIVER_TICK/LIBRARY_READY/DRIVER_READY distinguish polling and construction from
actual PLACE/DRAW output. Missing output is unknown/failure, not acceptance.

Installation pending committed-export RED/GREEN,34 kernel/43 actual bindings,
unchanged installed art, official dependency check and shared guarded upgrade.
No issue will be closed on test/build/installation success alone.
