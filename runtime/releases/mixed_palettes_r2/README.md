# Mixed tree palettes 0.3.1 - committed release candidate

Based on frozen ground R1 / installed0.2.7, source960ec39d; previous tree-only
prototype preserved in mixed_palettes_r1. Canonical shared runtime is untouched.
Author approved the R3 oak and requested installation2026-10-07; exact quote and
scene/input hashes: art/kermes_oak/release/r3/FINAL.json.

## Editor use

Independent controls: Ground: Desert/Greek (legacy whole-map ground), and
Trees: Desert/Greek (new tree placements only). Select Trees: Greek, then use
native date-palm placement to place Kermes oak. Greek pine/cypress/olive choices
use existing Mediterranean art. Switch Trees: Desert to place native counterparts
alongside them on either landscape. Already placed styles do not follow menu
selection; logical tile/type records persist in map/save data and growth inherits
its parent's style. Unmarked old date palms remain native. Changing Ground first
captures unmarked existing tree styles so it cannot repaint them incidentally.
Ground/building per-cell mixing remains L-18 future work; don't describe this
release as a complete mixed-terrain brush.

## Changes

- Fix loader requiring only two groups; validate pine3/cypress3/oak1 and full art.
- Approved R3:592 native oak images plus784 private dense fall sprites (49 per
 growth age/view). Native IDs, woodcutting, tree health/resources and fall tables
 remain unchanged. Smooth visual poses follow observed native image progress.
- Falling oak refreshed every Unity frame; simulation-aware bounded clock holds
 during pause. Interpolation trails observed progress by at most one phase and
 ends when native harvesting begins; no resource or fall-duration extension.
- Keep ground selection available independently of editor tree selection.

## Verification

Release build:0 warnings/errors.23 independent offline persistence/playback checks.
7 installed metadata bindings checked without loading/executing Unity/native code.
Fixture correction: eMappers is SHCDESE.Interop.eMappers (not .Enums.eMappers).
Full sprite export:592 native+784 dense images, exact source pixels/root pivots;
464 nonfall crops/pivots exactly match R1. All4 settled RGBA sheets match R2;
97 reopened quarter-pose geometry checks, unchanged materials and final normals.
These checks are not live acceptance. Actual Noesis menu/ghost/cut/pause/speed,
undo/copy-paste, mirrored placements, spreading and save/Skirmish need author QA.
Retired map-global headless probes are not wired into this release: they assume
the old two-group/global-style contract. Their original source remains preserved
in mixed_palettes_r1; no automatic game probe or desktop input is performed.

```powershell
dotnet build runtime/releases/mixed_palettes_r2/LandscapeThemes.csproj -c Release -p:GameDir=<game-directory>
dotnet run --project runtime/releases/mixed_palettes_r2/tests/PaletteTests.csproj -c Release
dotnet run --project runtime/releases/mixed_palettes_r2/tests/Bindings.csproj -c Release -p:GameDir=<game-directory> -- <game-directory>
python tools/check_oak_release_r3.py
python tools/install_mixed_trees_r2.py --game <game-directory> --install
```

Installer refuses dirty release paths, running game, changed0.2.7 baseline or an
existing install receipt. Exports/builds a commit, applies a bounded tree-only
file overlay with prior modified files moved into backup, restores on failure,
verifies all target bytes, records every modified file and other-plugin stat
changes. Source atlas/meta hashes and checked FINAL approval are required.
Receipt: runtime/out/mixed-trees-r2-installed.json; backup path recorded there.
To restore, preserve current patch files elsewhere then copy backed-up originals;
new kermes files can be renamed aside (old table/DLL doesn't reference them).
Do not replace the entire plugin folder with the small overlay.

## Art provenance

Jagobo, Animated Oak Trees, CC BY4.0. Original intake/licence/model/map hashes
and modification notice retained; attribution ships in tree CREDITS.txt.
No new external model/texture and no new Firefly pixels in this overlay.
Current installed status is determined by the receipt, not this candidate README.
