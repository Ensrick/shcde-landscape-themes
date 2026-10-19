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
