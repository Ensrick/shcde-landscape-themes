# L-20 startup transaction source correction —2026-10-19

Status: source-only correction admitted for a maintained compatibility build. This is
not an installation, native interception proof, art acceptance or closure of L-20.
The observed0.4.0/L-18 startup failure is not attributed to this latent defect.

## Proven defect and correction

The frozen R5 startup published PlacementPalettes.Current and a save registration
before eight placement hooks and four subscriptions completed. Tile and optional
tree constructors acquired hooks incrementally. A later exception reached an outer
logger without rolling back prior components. ThemeDriver published its callback
before its GameObject/component succeeded.

The maintained compatibility overlay uses one ThemeRuntime owner and explicit
reverse cleanup. Component trampolines are established before explicit activation;
Current/Ready and the driver callback publish after successful construction. The
driver checks the owning GameObject, preventing a component awaiting Unity's deferred
destruction from invoking a new owner's callback. Optional tree failure may preserve
ground only after complete tree rollback; rollback failure fails the parent runtime.

Successful detach removes a resource from ownership. A failed detach retains its
hook/trampoline/delegate/component roots and exposes original plus cleanup errors.
Faulted callbacks suppress theme mutation and retain native forwarding; some diagnostic
counters may still increment. This is not a universal inert-callback or zero-residual
claim after a failed detach. Another startup is refused while cleanup remains unresolved.

## Source ownership and UI

`runtime/legacy_compat/LandscapeThemes.csproj` explicitly selects nine maintained
sources and nine unchanged R5 files, without runtime/src or source globs. The added
ThemeButton compatibility adapter preserves the existing reflection-backed InEditor
API, inert Update/Attach signatures and bounded retirement notice. No dropdown or
new Framework selection bridge is created. Existing PaletteMap selection/serialization
and placement APIs are preserved. Framework remains the sole selector; the Greek
world/provider migration remains separate.

The proposed compatibility identity is0.4.2.2. Historical R5 and UI-retirement releases,
their recipes and installed evidence are unchanged. The project requires explicit
genuine GameDir/ExtenderDir inputs; official2.14.3 is the pending production-build
target. It adds no ByzantineSdk dependency and copies no third-party DLL into output.

## Script evidence and reproducible controls

Private actual-source checks reproduced93 failures in the original100-case startup
suite; the reviewed candidate passed100/100. Constructor/trampoline/activation failures
cover all18 hooks, both registrations, four subscriptions, observer boundary, applier,
driver construction/publication, reverse/idempotent cleanup, native forwarding results,
retained detach failures, retry, original exception identity and host replacement.

The observer tail separately reproduces6 failures among11 original checks and passes
11/11 with the candidate. Only the unchanged pre-acquisition module-file/hash/live-byte
guard prefix is replaced in that controlled test adapter. Acquisition/rollback,
Dispose and refresh callback bodies come from the actual selected source, against a
controlled backend. No game DLL is loaded and no native memory/detour executes.

Maintained checks are in `tests/landscape_failure/StartupTransactions.csproj` and
`test_startup_observer.py`. Existing family output isolation is retained. Canonical
ports and the genuine-reference production project still require Root's committed
build/check run; earlier private results are not relabeled canonical executions.

## Remaining gates

* Root's scoped source commit and isolated genuine official2.14.3 reference/Csc audit.
* Actual built-image UI retirement, ABI/native-site/dependency binding checks.
* Canonical100/11 controls and broader compatibility checks selected by Root.
* Separate author runtime acceptance; no game launch or activation is authorized here.

The qualified cleanup contract is synchronous startup with exclusive namespaced keys.
It does not establish arbitrary foreign key replacement, exception atomicity after an
unobservable API commit, general concurrent disposal or native-backend failure atomicity.
Deferred art assets after successful frames are outside startup rollback. Failed private
fixture preparations remain preserved in local engineering evidence; no failure was
reconstructed into an accepted runtime receipt.

## Committed-source qualification —2026-10-19

Source `45d174766dae75a2de03a9d7aa1fc7200a24f653` builds against the genuine
official2.14.3 cohort with zero compiler warnings/errors. Its0.4.2.2 artifact is
86,016 bytes, SHA-256 `f9dcf1dd2f3a310dc71bdb75604b04c4fbf3a35a463c5f3adf42eab261cb005f`.
Actual Csc readback contains18 selected production files plus2 generated files.

The committed managed startup controls pass100/100; the post-guard observer controls
pass11/11. These execute declared .NET hook/API/Unity/backend models. They do not
execute native callbacks. Built-image inspection passes: the retained InEditor body
matches the previous getter, Update/Attach are inert, and startup has no legacy menu
construction/update calls. The source-visible retirement survives compilation.

The explicit32-plugin static ABI/native-signature check substitutes this Landscape
artifact and the separately qualified Mounted0.1.5 candidate. It reports zero broken
plugins/errors and15 retained warnings. It does not qualify the future five-provider
DDS source bundle or live native coexistence.

All owned jobs closed and input bookends remained stable. Two collector failures
remain preserved: missing predeclared Framework references and a canonical-path alias.
Neither production nor startup Csc was repeated to fix those collectors. Eleven .NET
Framework reference assemblies have only post-build identities for the initial
production compilation; genuine game/official dependency/source/compiler inputs were
preheld. This is an explicit provenance limit, not a complete prelocked-build claim.

The exact local qualification record has SHA-256
`1517686e059c19f6af11b019095b363545ea4b280229bf772e58579649403720`;
Root independently read back30 named files/33 references. No game/installation or
author acceptance occurred. Further promotion needs the complete dependency bundle,
all compiler references pinned before that build, and the held native/runtime tests.
## Controlled building and map wrappers —2026-10-19

The existing StartupTransactions fixture now has143 passing controlled checks:
the previous100 result rows are unchanged, with18 building callback and25 map
lifecycle rows added in StartupBoundaries.cs/StartupChecks.cs. No production source,
project, frozen R5 release or dirty runtime/src file changed for this extension.

The building controls traverse the actual subscribed Postspawn/Predelete callbacks.
They cover valid global/type/origin records, supplied multi-tile lookup results,
mismatched/absent identities, neighbour preservation, rebuilt IDs, inherited ground
and Loading/EndMap gates. The out-of-int32 fixture result records the existing
checked-cast exception only: the native/public input range remains unproved, so this
is not a diagnosed game defect or a new refusal requirement.

All four ThemeMapLifecycle wrappers forward the exact original arguments/result,
reset map A before the original, preserve its exception identity and execute EndMap
in finally. Actual registered ThemeState/PaletteMap callbacks are invoked with
controlled map B, missing/corrupt payload and unload data. These are managed boundary
models; no native archive, save-game or Skirmish operation ran.

Qualification occurred before admitting the two fixture files. The physical inputs
remain explicitly partitioned:13 exact Git files from44196d4d358188f40910395fc64709a9b17c7af5
(11 C# files plus project/props), and two private proposed C# files. They were not
represented as one committed export. SourceRevisionId carries a private-fixture143
suffix. Actual Csc used13 manual sources plus2 generated files,164 references,
8 analyzers,2 analyzer configs and97 physical project/import/task files. All four
serial commands (offline restore, warnings-as-errors build, existing binlog reader,
and fixture execution) exited0; build warnings/errors were zero.

The shared polled deadline was240 seconds through observed child exit, with the
unchanged cleanup/metadata tail recorded separately; each command retained its180
second polled bound. Actual subject time was24.555 seconds and total closed time
41.379 seconds. OS commit limits were2 GiB per process/3 GiB per Job; observed owned
process/Job peaks were90,238,976/154,636,288 bytes. All5,365 input hash/identity
bookends matched, all5,367 outer and4 inner typed closes returned integer1, and the
owned Job reached zero with no cleanup error. An earlier dispatch failed the outer
Python-version preflight before output creation, SDK or child execution; it remains
a separate failed attempt, not an extra compile or fixture run.

The local closed readback is SHA-256
`9a161af292bf285278b975af91a0033b3c1e63fc22d837f697fc9d0dc38358d1`.
Actual RESULT is `6d06138c7b711507d5ebb6c3e3e2db904ca6b544b069ede69f4e507113663c19`;
outer EXECUTION is `4b347eeeb558012c66014f0add45bd0f8f9e73df0fd51b123af958a7e3daec3a`.
The private90,624-byte fixture DLL is
`c49d9c57d51a7d47d40e31a7b86a453ea401f440f7e8ba6b1bd3e5542c8c27de`.
The source-bound files are StartupBoundaries.cs
`2b10c5ecf227712dc77900f3277da2012991bee5226c93e87167df093c681e41`
and StartupChecks.cs
`684dbbab9079142a8a58134637127bc80b170a941970003126291e08d3b9498c`.

This qualifies controlled fixture content. It adds no runtime correction or install.
Native building allocation/footprints/event ordering and renderer cache behavior,
real archives/save reload/Skirmish, asynchronous or reentrant map ownership, and L-24
hot-path/frame performance remain unverified. L-18/L-20/L-22/L-23/L-24/L-25 remain
open; no current installed or author in-game acceptance is inferred.
