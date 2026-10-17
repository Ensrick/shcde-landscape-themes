# Retire the legacy selector, preserve existing content

The Framework is the sole landscape-selector owner. This is a narrowly scoped
transition correction for the author's duplicate-menu report of 2026-10-17.
It is **not** the completed Greek provider migration. Do not reinstall an old
LandscapeThemes assembly to regain its dropdown.

The current installed 0.4.2 binary has reviewed ABI adaptations not represented
by the dirty canonical runtime source. The recipe therefore operates on exactly
SHA-256 `A944C7C400C04D14F1BD95138F29158351C27502E1C6A0BF187A7A4099C5D017`.
It refuses every other baseline. Mono.Cecil is read from the installed BepInEx
bundle and is used as an offline build tool; no helper is installed in the game.

The output is LandscapeThemes **0.4.2.1**. `ThemeButton.Update` and `Attach` become
`ret`; its original constructor adds one `LogInfo` retirement notice. All other
executable methods, type layouts, fields, signatures, save/animal bridge and
native/render hooks are checked for preservation. Version metadata alone changes.
The original inline startup strings can still say 0.4.2 or describe its old menu;
the loader version and `LANDSCAPE_LEGACY_MENU_RETIRED` notice identify this repair.
`ThemeButton.InEditor` stays available to other callers.

On the next process start, no legacy ComboBox can be attached, even if `Attach`
is called directly. This is not a hot unload. Legacy saved appearances continue
to render; new Greek painting still needs the Framework provider and selection
bridge. Framework code, binaries, configuration and freeze investigation belong
to its active owning chat and must not be modified here.

## Reproduce and verify

Use a small owned work directory outside disposable art roots. Capture the current
log, baseline DLL/info/config and the Framework DLL/config hashes before mutation.
From a **committed export** of this folder:

```powershell
dotnet build LegacyMenuRetirement.csproj -c Release -p:GameDir="$gameDir"
dotnet bin/Release/net9.0/LegacyMenuRetirement.dll prepare $baselineDll $candidateDll $verificationJson $gameDir
python test_retirement.py --tool bin/Release/net9.0/LegacyMenuRetirement.dll --baseline $baselineDll --candidate $candidateDll --game $gameDir --report $testsJson
```

The tests exercise real production assemblies: old menu fails, candidate passes,
wrong input produces no output, repeated preparation is byte deterministic,
existing outputs cannot be overwritten, and an injected unrelated Start-method
change fails preservation. No stubbed Unity/Noesis call proves a live GUI result.

Run candidate and whole-installed `AbiCheck --native`. Install only the candidate
DLL and updated `info.json` through the main repository's shared guarded
`tools/abi/install_abi_migration.py` `new-files.json` upgrade transaction, naming
exact replacement hashes and committed source. Never touch Framework files.
Require game closed, shared install lock, backup/rollback, protected inventory and
receipt. If another agent is installing or its baseline changes, stop and reassess.

SE currency evidence currently reports 2.14.1 installed vs 2.14.2 stable. Do not
silently update it during the Framework freeze investigation. This UI retirement
uses no new API and removes existing UI execution; full Greek provider promotion
remains blocked by the separately tracked dependency/migration gates.

Author checks next launch: exactly one Framework selector, no old Byzantine/Desert
selector on editor re-entry, and existing mixed Greek content still renders.
Keep the issue open until the author confirms. The Framework freeze and complete
Greek provider migration are separate unfinished work.
