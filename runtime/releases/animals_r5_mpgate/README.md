# LandscapeAnimals 0.2.3.2

Multiplayer gate for 0.2.3.1 (FWP-U-36a). Same art, sizes, tone, placements, save data and
singleplayer gameplay as 0.2.3.1; boar stays disabled; same reviewed Script Extender builds
(2.14.1, 2.14.4, 2.14.6; [SE_REVIEW.md](SE_REVIEW.md)).

- In a multiplayer game or a Steam lobby the plugin makes no simulation write: no Hyena default HP
  or melee table change, no per-unit HP or speed write, no Greek-bear arrow/bolt damage override.
  Art and placement tagging stay on (they are visual and local).
- The global Hyena table entries it wrote in singleplayer are restored to the native values at
  every map, save or editor load and as soon as a lobby or multiplayer game is seen, so a later
  multiplayer world starts from the same tables as a peer that never had the plugin. An entry that
  another writer changed after us keeps that writer's value.
- Source: `src/` is `animals_r5_se2144/src` with the version string changed, plus
  `src/AnimalSessionGate.cs` (the gate and its write ledger) and the gate calls in
  `src/AnimalRuntime.cs`. Shared record/placement code still comes from `animals_r2/src`.
- Tests: `tests/check_mp_gate.py` (source gate: RED on animals_r5_se2144, GREEN here) and
  `tests/GateTests.csproj` (28 offline checks on the production gate source; 10 of them fail on a
  mutant with the multiplayer branch removed).
- Stage: `tools/diagnostics/install_animals_r5_mpgate.py --game <game>` builds from a `git archive`
  of the committed release and writes an `install_abi_migration` bundle (nothing is written to the
  game).

Startup log after install: `ANIMALS_READY version=0.2.3.2`, then per world one
`ANIMALS_MP_GATE stage=scan mode=SinglePlayer balance=on` line (or `mode=Multiplayer balance=off`).
INSTALLED does not mean author visual acceptance; L-28/C-LAND-03 stay OPEN, and multiplayer
behavior still needs a two-peer session.
