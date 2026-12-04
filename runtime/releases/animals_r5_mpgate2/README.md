# LandscapeAnimals 0.2.3.5: SE 2.15.0 and 2.15.2 compatibility

0.2.3.5 (2026-12-04) appends the official SE 2.15.2.0 version/hash pair to the 0.2.3.4 list; nothing
else changes. SE 2.15.1 and 2.15.2 were released on 2026-12-04, and 0.2.3.4 admits only 2.15.0.
Review in [SE_REVIEW.md](SE_REVIEW.md) ("0.2.3.5 addition").

## 0.2.3.4

Source-only compatibility candidate based on the installed 0.2.3.3 source `998cab00`.
It appends one reviewed official SE 2.15.0.0/version-hash pair; all existing animal behavior
and multiplayer/native eligibility protections remain unchanged. The exact tuple, callback
lifetime review and remaining qualification are in [SE_REVIEW.md](SE_REVIEW.md).
No product build, installation or live acceptance is claimed by this candidate.

The previous 0.2.3.3 installer deliberately checks its old source/installed cohort and is not an
installer for this proposal. A committed candidate and coherent dependency bundle need their
own reviewed staging/rollback receipt. Art/config bytes must remain unchanged.

## Preserved 0.2.3.3 behavior and historical verification

Skirmish fix for the 0.2.3.2 multiplayer gate (FWP-U-36a). Same art, sizes, tone, placements, save
data and singleplayer gameplay as 0.2.3.1; boar stays disabled; same reviewed Script Extender builds
(2.14.1, 2.14.4, 2.14.6; [SE_REVIEW.md](SE_REVIEW.md)).

- 0.2.3.2 treated any lobby object as multiplayer. The game's own single-player skirmish setup keeps
  a local lobby object (`Platform_Multiplayer.activeLobby`) for its slots during the whole skirmish,
  so 0.2.3.2 switched the animal balance off in every single-player skirmish (silent S5 run
  `run-20261127-131804`, `LogOutput.log` line 3263 `mode=Multiplayer balance=off`, while line 7619
  reports `multiplayerGame=False, skirmishMode=True`).
- 0.2.3.3: while a match runs (`Director.SimRunning`), only a real multiplayer match
  (`GameNetworkAPI.IsMultiplayerGame()`) counts; a lobby object counts only in the frontend, where no
  match runs. A real multiplayer match stays latched as multiplayer until the next world load.
- Unchanged from 0.2.3.2: no simulation write in multiplayer (no Hyena default HP or melee table
  change, no per-unit HP or speed write, no Greek-bear arrow/bolt damage override); the Hyena table
  entries written in singleplayer are restored at every map, save or editor load and whenever
  multiplayer is seen, only where the table still holds our value; an unreadable network state
  counts as multiplayer; a table-call failure disables balance writes for the process.
- Source: `src/` is `animals_r5_mpgate/src` with the version string changed, plus the reading and
  lobby rule in `src/AnimalSessionGate.cs` and `ReadNetwork`/`LogGate` in `src/AnimalRuntime.cs`.
  Shared record/placement code still comes from `animals_r2/src`.
- Tests: `tests/check_mp_gate.py` (source gate: RED on animals_r5_se2144 and animals_r5_mpgate, GREEN
  here) and `tests/GateTests.csproj` (48 offline checks on the production gate source; 8 fail on a
  mutant with the 0.2.3.2 lobby rule, 2 on a mutant without the multiplayer latch).
- Stage: `tools/diagnostics/install_animals_r5_mpgate2.py --game <game>` builds from a `git archive`
  of the committed release and writes an `install_abi_migration` bundle (nothing is written to the
  game).

Log after install: `ANIMALS_READY version=0.2.3.3`. Each gate line now ends with its inputs, for
example after a single-player skirmish load:
`ANIMALS_MP_GATE stage=scan mode=SinglePlayer balance=on applied_default_hp=1 applied_melee=88 restored_default_hp=0 restored_melee=0 melee_entries=88 mp_game=False sim_running=True lobby=True lobby_counts=False mp_latched=False unreadable=False`.
A world-change line ends with `inputs=none`. INSTALLED does not mean author visual acceptance;
L-28/C-LAND-03 stay OPEN, and multiplayer behavior still needs a two-peer session.
