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
