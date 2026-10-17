# Greek

Separate landscape-content consumer for **Landscape Framework0.3.1**.
Plugin0.1.0 / `Ensrick.GreekLandscape` / stable template `ensrick:greek`.

**Setup candidate, not installed and not world-ready.** Framework0.3.1 accepts
third-party editor presentation; its current world adapter handles European
only. See `../../docs/GREEK_FRAMEWORK_031.md` for the exact integration gap and
handoff contract. This plugin supplies no competing hooks or menu.

Build with explicit local paths:

```powershell
dotnet build runtime/greek_landscape/GreekLandscape.csproj -c Release -p:GameDir="<SHCDE installation>"
dotnet run --project tests/greek_landscape/Registration.csproj -c Release
python tools/prepare_greek_landscape.py --source-theme "<existing theme directory>" --output "<owned work directory>/greek-assets.json"
```

`FrameworkDir` optionally selects the installed framework assembly directory.
No dependencies or artwork are copied to the build. `Development.EnableEditorPreview`
is off by default. A future prepared editor pack must use label `Greek` and ID
`ensrick:greek`; the framework validates its paths, graphics and GUI resources.
Preview registration explicitly reports `world_ready=false`.

Keep current art, credits, original inputs and historical saved `byzantine`
identities. The Greek display name does not authorize destructive renaming of
legacy map/save fields. No public art licence or redistribution is inferred.
