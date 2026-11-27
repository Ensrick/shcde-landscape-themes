# LandscapeAnimals changelog

## 0.2.3.2 (2026-11-27; PROPOSED, staged, not installed)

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
