# Maintained legacy renderer compatibility

Owning source for L-20 startup rollback; Framework remains the sole landscape selector.
The Greek provider migration and author acceptance of tree/art behavior remain separate.

`LandscapeThemes.csproj` explicitly selects ten maintained sources and nine unchanged
`tree_identity_r5` sources. No wildcard includes, no `runtime/src`, and no active frozen
`ThemeButton`. The source-visible adapter retains the existing `InEditor` field/getter,
inert `Update`/`Attach` signatures and bounded retirement notice. PaletteMap selection,
serialization and placement APIs stay unchanged; no new selection UI or bridge is added.

The proposed identity is 0.4.2.3 in the project and `ThemePlugin.Version`. Root must admit
that identity with the source. The previous installed retirement and all frozen build/
installation recipes remain historical and unmodified. This is not the completed
Framework painting migration, a deployment recipe, or permission to install.

Supply `GameDir` and an explicit genuine `ExtenderDir` for official2.14.3. The project
has no installed-SDK fallback and no ByzantineSdk reference. All17 genuine references
are non-copy-local. Use the existing isolated offline build/Csc-capture convention;
local `Directory.Build.props` defaults outputs into ignored root `work/legacy_compat`.
For a private proposal build, additionally pass the genuine R5 `FrozenSourceDir`.

`tests/landscape_failure/StartupTransactions.csproj` compiles actual managed startup
sources with controlled engine/API/hook/art boundaries and runs the100 startup checks.
Its default source is this overlay; `StartupSource`/`FrozenSource` can select immutable
exports. Existing test-family Directory.Build.props owns isolated test output paths.

`test_startup_observer.py` runs the exact11 post-guard checks twice (frozen RED/current
GREEN), requiring explicit source/frozen/pwsh/work paths. Its tiny guard-prefix adapter
is fixed by digest, and all acquisition/rollback/callback/Dispose bodies come from
the selected real source. It makes no native-guard, native-backend, Unity or game claim.

No historical source, recipe, art or dirty runtime source should be edited to maintain
this overlay. Root owns ledger/ownership admission and future release promotion.

## Optional shared tile refresh (private source candidate)

The optional APIShared binding uses only the public tile-refresh registration contract.
It adds soft load-order dependencies on APIShared and the older Pathfinding/Bugfixes
entry owners. No APIShared implementation source or required assembly reference is
compiled into this renderer. The original UI retirement, palette format and art stay.

If the provider or the complete new feature surface is absent, the existing guarded
legacy D90D0 hook and its before-Original observation remain. If the new surface is
present, this consumer prepares its disabled shared registration and retains only its
independent 707DB zero-paint hook. A malformed surface or refused registration fails
startup; it never attempts a competing D90D0 fallback. There is no delayed registration
or WhenReady retry that could outlive the owning startup.

Shared registration is enabled after this palette owner's persistence, eight managed
hooks and four subscriptions are prepared. Shared callbacks run after the native
helper returns, within the same synchronous outer brush scope; legacy callbacks run
before it. This ordering difference is explicit. A tile refresh is not a general
accepted-terrain notification: Ready/Loading, brush scope and coordinate validation
still gate the actual palette record, and 707DB remains necessary for zero-paint writes.

Retirement faults the concrete observer first and independently retires both owned
resources. Already captured shared callbacks cannot mutate through a successor owner.
Failed detach remains retained; supported explicit successful retirement removes its
own retained root. This preserves the existing synchronous-startup/exclusive-key
qualification boundary, not a claim about arbitrary concurrent lifecycle or opaque
provider commits.

0.4.2.3 (2026-12-04, rig only, not installed) carries this binding: with an APIShared build
that has `TileRefreshBroker` (develop f255291, not in released 0.84.0) and Pathfinding 0.1.18,
both now share 0xD90D0 instead of whichever loaded first refusing the other. Its controlled
checks are `tests/landscape_failure/tile_refresh/TileRefreshObserverChecks.csproj` (11 retained
observer checks + 17 consumer checks, from Codex's 2026-12-02 qualification v2) and
`StartupTransactions.csproj` (now on `tile_refresh/StartupBoundaries.cs`). `test_startup_observer.py`
pins the 0.4.2.2 observer prefix and stays the historical L-20 control for that source.
Fixtures stop at controlled native guard, provider, hook and game-API leaves; native
execution and art acceptance come from the rig run and the author.
