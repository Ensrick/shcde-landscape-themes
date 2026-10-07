# Mixed tree palette runtime0.3.0 — PROPOSED

Self-contained source snapshot based on frozen ground R1 (0.2.7), source commit
960ec39d4f786b461158ab52f5683b4bc33b6f71. Canonical shared runtime is preserved.
`baseline_sources.json` pins the inherited files. This is a tree-only phase of
the mixed-landscape plan; ground/building painting is still map-global.

```powershell
dotnet build runtime/releases/mixed_palettes_r1/LandscapeThemes.csproj -c Release -p:GameDir=<installed-game-directory>
dotnet run --project runtime/releases/mixed_palettes_r1/tests/PaletteTests.csproj -c Release
python tools/stage_mixed_trees_r1.py --game <installed-game-directory>
```

Stage script exports/builds this snapshot from a commit and verifies the installed
0.2.7 baseline, then prepares a small local patch package. It never installs,
launches the game or edits other plugins. Art review is pending; no FINAL or
deployment verdict exists. See `docs/research/mixed_palettes_r1.md` and
`art/kermes_oak/README.md` for limitations, reproducibility and required live QA.
Existing optional headless audits were inherited unchanged: they certify neither
the new oak lifecycle nor mixed native placement hooks. Do not launch them in
this session; the author tests the game.
