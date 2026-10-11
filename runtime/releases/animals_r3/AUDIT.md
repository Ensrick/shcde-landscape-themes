# Lifecycle correction audit — 2026-10-11

Astra self-audit plus independent boar_native_audit agent source review: no
blocking defect found in the narrow0.2.1 owner correction. Live proof remains open.

Actual0.2.0 Plugin.OnDestroy/AnimalDriver.Update replay fails with
TRANSIENT_SHELL_DESTROYED_PERSISTENT_DRIVER. Same regression passes0.2.1.
Candidate21 checks additionally execute actual Awake, shell destruction and
driver Update: late/delayed native callback, delayed/missing palette, duplicate
Awake, disabled/unreviewed dependencies, partial host allocation, construction
failure, isolated balance failure and idempotent true-owner shutdown.

Boundaries: BepInEx/config/log, Unity GameObject callback dispatch, dependency
verification result, CrusaderLibrary notification, LandscapeBridge and
AnimalRuntime construction/tick/disposal are fixtures. Old Awake is not bypassed
or rewritten: its regression seeds the post-subscription state and calls the
actual failed OnDestroy. Candidate actual Awake uses a separate test-only
AnimalDependencies implementation. Production exact SE hash/version guard is
unchanged, has no runtime bypass and is backed by actual installed-binding gates.
Native hooks, balance writes, actual Unity dispatch and output are not proved by
these tests. Prior34 kernel/43 installed-binding and7792-key artwork gates remain.

Remaining production source links to frozen R2. AnimalRuntime.cs is copied only
to correct its readiness version log0.2.0 to0.2.1; no behavior differs. Source diff
guard compares that file exactly before deployment. No AI/art/stat/save changes.
Callbacks signal readiness only; all Unity/hook initialization stays on main
driver Update. Static log/path captured before shell loss. Stop flag prevents
shutdown resurrection. Missing dependencies and startup failures leave native
behavior with bounded logs. Driver loss is terminal for this process, not an
unsupported hot-reload promise.

Installer exports committed paths only, verifies old failed DLL hash, unchanged
native/resources/landscape/SE inputs, existing atlas hashes and preserved config.
Regression identity checks reject unexpected RED or incomplete GREEN. Shared
closed-game lock/backup/protected inventory/candidate and whole native ABI gates
remain mandatory. No game launch/desktop operations. Installation is not live QA.
