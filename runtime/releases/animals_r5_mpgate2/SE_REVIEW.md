# Script Extender review for LandscapeAnimals 0.2.3.1

Date: 2026-11-26. Reviewer: Claude (Opus 5.5). Scope: the Script Extender members this
plugin binds to, compared between the reviewed baseline v2.14.1 and v2.14.4 (installed) and
v2.14.6 (latest official, staged, not installed).

## Why the plugin pins exact binaries

`AnimalRuntime` hooks the Extender's private wrapper
`SHCDESE.Detours.BulkMapEditorDetours.c_game_editor_place_animal_hook_impl` and reads
`GameUnit`/`GameProjectile` fields through offsets compiled into the plugin. A layout change
would read the wrong memory without any load error, so the plugin refuses any unreviewed
Extender build. On SE 2.14.4 the 0.2.3 build refused (`ANIMALS_REFUSED unreviewed SE binary`,
silent background launch of 2026-11-26 11:35, run `byz-20261126-113511-4c0bc5`).

## What was compared

Source: upstream tags in `../shcde-script-extender` (`git diff v2.14.1 v2.14.6 -- src`).

| Member used by the plugin | Source file | Change 2.14.1 -> 2.14.6 |
|---|---|---|
| `BulkMapEditorDetours.c_game_editor_place_animal_hook_impl` (hooked) | Detours/BulkMapEditorDetours.cs | none |
| `GameUnitManagerAPI.IsValidId`, `TryGetUnitById` | API/GameUnitManagerAPI.cs | none |
| `GameProjectileManagerAPI.TryGetProjectileById` | API/GameProjectileManagerAPI.cs | none |
| `ModSaveDataAPI.RegisterModDataHandler` / `UnregisterModDataHandler` | API/ModSaveDataAPI.cs | none |
| `CrusaderLibrary.LibraryLoaded` | API/LowLevel/CrusaderLibrary.cs | none |
| `UnitR3EventHooks` create, delete, projectile damage, visual spawn/remove, and their event args | EventAPI/ | none |
| `GameProjectile.r_ProjectileType` | Interop/GameProjectile.cs | none |
| `GameUnit` fields read: `r_AliveState`, `r_GlobalId`, `r_UnitChimp`, `r_CurrentHealth`, `r_MaxHealth`, `r_TribeLeaderUnitId`, `r_Direction`, `r_SpriteAnimationGroup`, `r_CurrentSpriteAnimationFrame`, `r_AIState` | Interop/GameUnit.cs | none to these fields. The only edits rename two unnamed fields with the same type and offset (`N000001A6` -> `r_CanAutoEngageInMelee` at 0x2CC, `N000001C2` -> `r_AttackingUnitGlobalId` at 0x33C), so the struct layout is unchanged |
| `GameTribeManager` (only passed through as `NativePointer<GameTribeManager>`) | Interop/GameTribe.cs | `GameTribe` field types were split/merged at 0x5CC and 0x628-0x64E with the same total size; the plugin reads no `GameTribe` field |

Other 2.14.2-2.14.6 changes (map archive, mod manager, asset manager, map loader "original once"
fix, audio hooks, main menu, deployment paths) are outside the members above. The map loader fix
runs below the managed `EngineInterface` methods the plugin wraps, and does not change their
signatures.

## Binaries admitted

| Version | SHA-256 of official `SHCDESE.dll` | Source of the hash |
|---|---|---|
| 2.14.1.0 | `b170f163...c80d780` | carried over from 0.2.0-0.2.3 |
| 2.14.4.0 | `e1b73d1e...283e7d37` | installed `BepInEx/plugins/000shcdese/SHCDESE.dll`, 1,587,200 bytes |
| 2.14.6.0 | `904f735a...a3f61d` (full values in `src/AnimalDependencies.cs`) | official 2.14.6 bundle staged by the SE update gate, 1,587,712 bytes |

Limits: this is a source review against the upstream tags plus the AbiCheck member check of the
installed plugin set. It assumes each official binary was built from its tag. It is not live
proof that animals render or behave correctly; that needs a game session and the author's eye.

## 0.2.3.2 addition (2026-11-27, FWP-U-36a gate)

The gate adds two Extender members, both static and read on the main thread only:
`GameNetworkAPI.IsMultiplayerGame()` (`Platform_Multiplayer.MPGameActive` or
`Director.instance.MultiplayerGame`) and `GameNetworkAPI.IsLobbyEnvironment()`
(`Platform_Multiplayer.instance.activeLobby != null`; a Debug-level log line when false, filtered at
the shipped `LogLevel = Information`). Both are byte-identical in `src/SHCDESE.BepInEx/API/GameNetworkAPI.cs`
lines 1117-1135 at v2.14.1, v2.14.4 and v2.14.6. The projectile callback calls neither: it reads the
flag the main-thread scan published.

## 0.2.3.3 addition (2026-11-27, skirmish lobby fix)

No new Extender member. The same two `GameNetworkAPI` calls are read every scan (the lobby call no
longer short-circuits behind `IsMultiplayerGame`), plus one game member from `Assembly-CSharp.dll`
(installed build, SHA-256 `bc8b6a395f01d48557db413600c8dd8d1fdfd3abdf97bfbbb68a3c56b04fd789`):
`Director.instance` and `Director.SimRunning` (getter of `engineRunning`). Where the game sets the
three flags (decompiled with ilspycmd from that build, read only):

| Flag | Set | Cleared |
|---|---|---|
| `Director.multiplayerGame` | `Director.StartMultiplayerGame`, called from the `FRONT_Multiplayer` lobby update when the lobby's `startGame` is `GO!` | `Director.EndMultiplayer`: `stopSimThread` (only while the sim ran: game over in `GameData`, leaving through `EditorDirector.stopGameSim`) and `Director.Awake` |
| `Platform_Multiplayer.MPGameActive` | `monitorHostGameStart` (host) and the `StartGamePacket` case of `processMessage` (client), after `startSimThread` | `init`, `initFastFollowOn`, `exitMP`, and `GameData.InitGameInfo` at every map load |
| `Platform_Multiplayer.activeLobby` | Steam lobbies (`CreateLobby`, `JoinLobbyResult`, `SetActiveLobby`) and the local single-player skirmish lobby in `FRONT_Multiplayer.doOpen(skirmishSetup)`, `RestartSkirmishGame`, `StartCustomTrailMission` | `exitMP` (also at the start of `doOpen` outside co-op) |
| `Director.engineRunning` (`SimRunning`) | `startSimThread`: `EditorDirector.postLoading` (campaign, mission, save, editor) and `FRONT_Multiplayer.StartSkirmishGame` right after the load; multiplayer at the synced start | `stopSimThread` |

The skirmish evidence matches this: in S5 run `run-20261127-131804` the Byzantine preview line 3244
logs `multiplayer=False, networked=True` (`IsMultiplayerGame` false, `IsNetworkedEnvironment` true)
and the self-test line 7619 logs `multiplayerGame=False` (`Director.MultiplayerGame`), so the
0.2.3.2 `mode=Multiplayer` at line 3263 came from the lobby test alone.

## 0.2.3.5 addition: official SE 2.15.2 (2026-12-04)

Reviewer: Claude (Opus 5.5). Tuple appended: assembly version `2.15.2.0`, SHA-256
`56c2c172284dc8401298cb4bee81cb7969c6970183cbb0d751b9ca5749bab5b6`, from the official package 79262103
(`SHCDESE.zip` sha256 `81d65702d56db8e300a792cd7615ce8da0a954b84da8ebbe6accecd8b5020568`, equal to the
GitLab registry digest), release v2.15.2.

Source compared: the public GitLab compare `v2.15.0...v2.15.2` (9 commits, 8 files; saved in
`shcde-framework-plan/.local/se215-api084-txn-20261203/se-2.15.2/SOURCE_COMPARE_2.15.0_2.15.2.json`).
The only C# changes are `API/GameAIManagerAPI.cs` (a new `TryGetCurrentSpeechText` overload keyed by
message type; the old overload stays, marked obsolete), `IO/DeploymentPathSafety.cs` (`RequireNoLinks`
skips unreadable ancestor folders) and `ManagedHooks/ILHooks/OnScreenText_ILHooks.cs` (uses the new
overload). None of the members in the table above, the editor placement wrapper, the unit/projectile
event args or the `GameUnit`/`GameProjectile` layouts changed. The comparison algorithm and earlier
tuples are unchanged. Same limits as the 0.2.3.4 review: no native, gameplay or multiplayer proof.

## 0.2.3.4 proposed addition: official SE 2.15.0 (2026-12-01)

Candidate state: source only. The reviewed binary tuple is assembly version `2.15.0.0`
and SHA-256 `e4e4694d948eee7b6704cf9ed7a45c52239d03b63fdde5924e4a111279c5f132`
(1,602,560 bytes), from the official 2.15.0 bundle, source commit
[`40cf03c117abe9f89b07afb2d9040fd5c365b522`](https://gitlab.com/rawra-stronghold-crusader/shcde-script-extender/-/tree/40cf03c117abe9f89b07afb2d9040fd5c365b522).
The exact tuple is appended; the version/hash comparison algorithm and prior tuples are unchanged.
No wildcard, configuration bypass or speculative future version is introduced.

The consumer baseline is the installed Animals 0.2.3.3 source
`998cab00d1f0bb55e88c0aee30106ac260c9a061`, not the separate unfinished health-owner draft.
The reviewed private editor wrapper still has the five original parameters and Int64 return.
SE 2.15 changes the mirrored placement route: each copy gets fresh unit-create Pre/Post dispatch
inside the enclosing editor placement call. Animals' existing AnimalPlacementScope already encloses
the whole editor wrapper,
so those copies remain inside the same bounded ThreadStatic placement context and are independently
validated through the Post-create ID/type/global-identity checks. No consumer placement rewrite is added.

The new pooled projectile/visual event arguments are borrowed callback data. The current Animals
handlers use them synchronously: Create/Delete copy scalar identity data; visual handlers retain
only renderer-instance/unit IDs; projectile adjustment reads and writes the current callback only.
They retain no event-args object, Chimp callback payload or native pointer across callback return.
The reviewed GameUnit/GameProjectile fields and named API/layout contracts used by this baseline
have no identified source incompatibility in the compared cohort. The multiplayer/lobby/SimRunning
rule remains unchanged and its unreadable-state refusal remains in force.

Limits: source review plus the staged official consumer/SDK linkage gate does not prove native
hook forwarding, mirror gameplay, pooled dispatch under the actual game, complete animal balance,
rendering, save/load or multiplayer peer behavior. Exact source/binary cohort verification,
production compilation and the relevant existing tests precede any coherent dependency install.
A silent launch of the actual installed candidate precedes author testing. L-28/C-LAND-03 remain
open, and visual/feel acceptance stays with the author. No private SE binary is built or installed.
