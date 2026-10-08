# LandscapeAnimals0.1.0 candidate

**PROPOSED / compiled, not installed.** Separate companion to installed
LandscapeThemes0.4.2; does not edit its dirty canonical sources, GUI, terrain,
trees, existing records or previous releases. Art3D review is separately pending.
Default `General.Enabled=false`; absent `animals/frames.tsv` means native art
with diagnostic placement tracking only. This capsule is not a game-ready pack.

## Runtime contract

- Hard dependencies: Script Extender2.14.1 and LandscapeThemes0.4.2. Latest
  official2.14.1 matched the installed DLL on2026-10-08; no dependency update.
- Read-only named reflection bridge to LandscapeThemes: PlacementPalettes.Current,
  Map, Ready, Loading; PaletteMap.Selected; ThemeButton.InEditor. Exact getter
  types/staticness and readonly Map field are guarded at startup and verified
  against the actual installed assembly using offline Mono.Cecil tests. A future
  palette API should replace this bridge; no private field writes.
- Managed hook around SE's named `c_game_editor_place_animal_hook_impl`, not just
  OnAnimalPlace.Pre. SE mirrors call the native original **before** that Pre event.
  The enclosing thread-local scope captures all synchronous UnitCreate.Post
  callbacks for eligible deer/hyena placements, and unwinds on exceptions.
- Capture uses public one-based UnitCreate return ID plus named live native
  global identity/type. Coordinates and pooled renderer IDs are not saved.
  Each record is global ID + native carrier + chosen style + provisional variant.
  Selecting the dropdown never revisits records. Old/unrecorded animals stay native.
- Greek deer/stag provisional two-entry bag exhausts both before repetition;
  deterministic mixed global ID first choice and persisted continuation. Native
  gazelle sex/age routing may supersede it after the demographic/frame audit.
- A unique `LandscapeAnimals.Palettes` ModSaveData handler preserves records in
  maps and saves. Four exact EngineInterface load/create hooks reset **before**
  native load/metadata, not after metadata. Missing metadata cannot inherit the
  previous map. Corrupt input clears runtime records, retaining native visuals.
  Kernel parser itself is transactional. Slot reuse is checked against live
  global ID/type, and failed deletion retains metadata.
- Public UnitUnityVisualSpawn/Remove events bind pooled SpriteRenderers to
  native slots. SetBodySprite calls the original first, then resolves that live
  identity's saved style and exact native image/alt/variant entry. No global bank
  replacement. Unsupported, missing, unrecorded or submerged/chopped-foot draws
  stay native. No renderer tint intended for team colours is applied to wildlife.
- Hook/subscription/save-registration failure attempts cleanup of every owned
  resource; errors are logged. No event arguments/native stats/orders are modified.

## Frame-table format for the later approved exporter

UTF-8 TSV begins with `AnimalSprites/1`. Blank/comment lines allowed.
Each row has12 columns:

```text
nativeChimp  nativeGM  image1Based  alt0or1  variant  atlas.png  x  y  width  height  pivotX  pivotY
```

Atlas rectangle origin is top-left; pivot is Unity bottom-left normalized.
PNG atlas filenames must be local flat names. Each exact native key is unique;
all crop/pivot/path/number validation is transactional. Loader checks texture
rectangle bounds, uses point filtering and100 Unity pixels per unit. Actual
source render scale, ground anchors and atlas/native phase correspondence still
need final validation. The custom Sprites/Default material is RGB-only. Separate
native shadow layers must be audited before export to avoid double shadows.

Native read-only audit (`tools/audit_animal_frames_r1.py --game <installed game>`):
gazelle bank2696 sprite records, normal indices0–2103 with gaps and640 alt images;
hyena1200 records, indices0–943 and256 alt. SpriteMapping renderer images use
index+1. Exact indices and source hashes in ignored
`work/animals_r1/native_audit/inventory.json`; local contact sheets are evidence,
not imported Firefly art for distribution. Classification is not yet verified.

`Diagnostics.TraceFrames=true` emits bounded `ANIMALS_FRAME` tuples (up to4096
unique per map): carrier,GM,image,alt,direction,animation-group,local-frame,AI-state.
`ANIMALS_PLACE` logs captured identity/style/variant; `ANIMALS_METADATA` logs reload
count. This diagnostic mode is not proof that replacement art works.

## Offline checks

```powershell
dotnet build runtime/releases/animals_r1/LandscapeAnimals.csproj -c Release
dotnet run --project tests/animals_r1/Kernel.csproj -c Release
dotnet run --project tests/animals_r1/Bindings.csproj -c Release "-p:GameDir=<game>" -- "<game>"
```

Production pure records/scope/frame-table logic passes30 behavioral checks:
style immutability, pair bag, duplicates, identity collisions/reuse, native
fallback, maps/save continuation, corruption/reset and scope isolation/unwind.
Actual installed assemblies pass27 read-only contracts: SE version/hash, all
private bridge getters, native field offsets/stride, one-based unit lookup and
exact managed hook signatures. Build zero warnings/errors. These do **not**
prove live R3 callback ordering, pooled visual coverage, native offspring metadata,
save/load integration, phase mapping or coexisting mod behavior. Those remain QA.

## Gate before installation

Do not copy this DLL to the game yet. Complete source art review, complete
phase/age/alternate/shadow/ghost/birth routing, atlas coverage and functional
integration probes first. Recheck official dependency currency, build from the
committed export, run existing ABI/coexistence gates and use the shared install
lock/journal/rollback receipt while the game is closed. The author launches and
tests; agents do not control the desktop or launch the game.

Live acceptance plan: Greek and Desert animals side-by-side; change dropdown
without old visuals changing; move/turn/graze/run; hunt gazelles through corpse
removal; wolf attack/death; save editor map/load Skirmish/save/reload; births;
map A→B/new map; delete/recreate; map rotations; ghosts and shadows; disabled
plugin/missing art/corrupt metadata fallbacks. L-28 stays open until verified.
