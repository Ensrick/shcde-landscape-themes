# LandscapeAnimals changelog

## 0.2.3.5 (2026-12-04; PROPOSED, built from this commit, not installed)

- Admit the official Script Extender 2.15.2.0 `SHCDESE.dll` with SHA-256
  `56c2c172284dc8401298cb4bee81cb7969c6970183cbb0d751b9ca5749bab5b6` (package 79262103, release v2.15.2).
  The 2.14.1/2.14.4/2.14.6/2.15.0 pairs stay admitted; every other build is still refused before the
  driver is constructed. No member the plugin uses changed between 2.15.0 and 2.15.2 (SE_REVIEW.md).
- Version 0.2.3.5 in the assembly, BepInPlugin, info.json and log lines. No behavior change.

## 0.2.3.4 (2026-12-01; PROPOSED source candidate, not built or installed)

- Admit only the reviewed official Script Extender 2.15.0.0 DLL with SHA-256
  `e4e4694d948eee7b6704cf9ed7a45c52239d03b63fdde5924e4a111279c5f132`.
  Existing exact 2.14.1/2.14.4/2.14.6 pairs remain admitted; every other version/hash
  remains refused before the persistent driver is constructed. See [SE_REVIEW.md](SE_REVIEW.md).
- Preserve the installed 0.2.3.3 source behavior from `998cab00d1f0bb55e88c0aee30106ac260c9a061`:
  multiplayer/session gate, HP/default-health/melee/projectile/speed rules, boar disabled,
  art and save metadata, placement scope and lifecycle. Only release metadata/log versions change.
- Offline product compilation, binding tests, coherent dependency deployment and silent installed
  launch remain required. This source review is not native gameplay or visual acceptance.
- info.json Version is 0.2.3.4 (7a16019 bumped the assembly and log lines but left info.json at
  0.2.3.3). Metadata only; no code change.

## 0.2.3.3 (2026-11-27; PROPOSED, staged, not installed)

- Fix 0.2.3.2 switching the animal balance off in single-player skirmishes. Its networked test was
  `IsMultiplayerGame() || IsLobbyEnvironment()`, and `IsLobbyEnvironment` (SE 2.14.6
  GameNetworkAPI.cs:1126-1135) is only `Platform_Multiplayer.activeLobby != null`. The game's
  single-player skirmish setup (`FRONT_Multiplayer.doOpen` with `skirmishSetup`, and the restart and
  custom-trail paths) stores a local lobby object there for its slots, and it stays set while the
  skirmish runs. Silent S5 run `run-20261127-131804`: line 2723 `mode=SinglePlayer balance=on`
  (main menu), line 3209 `stage=world-change mode=Unknown` (skirmish load), line 3263
  `mode=Multiplayer balance=off`, while line 3244 shows `multiplayer=False, networked=True` and line
  7619 `multiplayerGame=False, skirmishMode=True`.
- New rule: a lobby object counts as networked only while no match runs (`Director.SimRunning`
  false: frontend lobby screens). Inside a world only `IsMultiplayerGame()`
  (`Platform_Multiplayer.MPGameActive || Director.MultiplayerGame`) counts. A real match sets
  `Director.MultiplayerGame` when the lobby fires "GO!" (before the load) and `MPGameActive` at the
  synced start, so it is caught while loading and while running; once read, it stays latched until
  the next world load. A single-player skirmish sets neither flag.
- The transient `mode=Unknown` at a world change is by design: the load hook restores our table
  writes and closes the gate before the native load. Ticks wait for the load to finish, the next
  scan is due at once, and every scan decides again, so a single-player world returns to
  `SinglePlayer balance=on` on the first scan after the load (only `Faulted` is terminal).
- Gate lines also log when balance is applied without a mode change (landscape ready later), and
  end with their inputs (`mp_game sim_running lobby lobby_counts mp_latched unreadable`, or
  `inputs=none` for a world change). Everything else is unchanged from 0.2.3.2.

## 0.2.3.2 (2026-11-27; INSTALLED 13:00 America/Chicago, receipt ../shcde-byzantine-mod/runtime/abi/receipts/20261127-125944.json)

- Multiplayer gate (FWP-U-36a). 0.2.3.1 changed the simulation in every game: the Unity-driver
  scan (AnimalRuntime.cs Tick, every 0.5 s) set the global Hyena default HP 12000 -> 5000, halved
  the Hyena melee table against every unit type and wrote per-unit HP and bear speed, and the
  projectile handler set arrow/bolt damage on Greek bears to 15000. The plugin declares no
  NetworkMode (Clientside), so a peer without it could join and the tables then differed between
  peers. The global changes also outlived their world: SE's unload `ClearOverrides` does not undo
  RedBird `SetValue`, so a singleplayer map followed by a multiplayer game kept 5000/half melee.
- Now every scan first asks the main thread whether a multiplayer game
  (`GameNetworkAPI.IsMultiplayerGame`) or a Steam lobby (`IsLobbyEnvironment`) is active; an
  exception counts as multiplayer. Only a confirmed singleplayer world allows balance writes, and
  the projectile handler reads only that published flag, which every world load clears.
- The Hyena table entries the plugin wrote are recorded with the value written and restored to the
  native value at every map/save/editor load and whenever multiplayer is seen, only where the table
  still holds our value. A table-call failure disables balance writes for the process (fault).
- Bounded `ANIMALS_MP_GATE` log lines (state changes and restores, at most 64 per process, with a
  final cap line). Singleplayer values, art, placement, save data and boar status are unchanged.

## 0.2.3.1 (2026-11-26)

- Run on the installed Script Extender 2.14.4 and the next official 2.14.6. 0.2.3 refused both
  (`ANIMALS_REFUSED unreviewed SE binary`) and kept the native animals. The exact-binary guard
  now admits 2.14.1, 2.14.4 and 2.14.6 after a source review of every Extender member the plugin
  uses ([SE_REVIEW.md](SE_REVIEW.md)). Unlisted builds are still refused.
- Include Sol's committed polling change (04e99a7): the half-second deadline now runs before
  palette reflection, and the fixed default table is enumerated directly. It was tested offline
  and had not been installed.
- Art, frame tables, pivots, sizes, tone, placements, save data and boar status are unchanged
  from 0.2.3; the installer copies the 0.2.3 art bytes and checks them.

## 0.2.3 (2026-10-13)

Reduce displayed animal size20% from0.2.2 via80PPU, retain R4 direction repair.
Give all11 atlases a mild10% saturation/6% fixed-pivot contrast lift. Preserve
alpha/shadows, frame metadata, approved source scenes and all gameplay.
