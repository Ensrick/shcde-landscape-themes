# Boar integration R6 — PROPOSED, not installed

The author authorized boars on the Byzantine palette's camel editor slot.
Walking contact uses **normal native close-melee reach**, superseding literal
body overlap. Contact with a worker/soldier or confirmed damage alerts the
**whole same boar group**, without alerting nearby unrelated wolves/hyenas.
The current installed animal release remains **0.2.3**.

## Candidate

- Native camel button is `MAPPER_BEAR=223`, yielding camel47. The complete
  editor-placement wrapper receives `MAPPER_HYENA=227` for future Byzantine
  placements only, yielding87 with saved Greek variant2. Native placement
  creates a fresh tribe before spawning the group. Desert mapper223 forwards
  unchanged. Existing placements are never inferred from the dropdown.
- Group authorization uses **tribe slot plus native tribe global identity**.
  Accepted close-contact proof comes only from197b20 inside that same unit's
  195170 acquisition scope. Reciprocal assignment and unscoped predicates are
  excluded. Damage proof uses nongeneric official-SE producers after their Pre
  subscribers and before Post subscribers; skipped originals do not qualify.
- All same-group boars can use the authorized target. Current candidate tuning:
  400simulation-tick lease and8-tile encounter leash; these are candidate values,
  not author-approved balance. Retaliation can identify siege attackers too;
  siege presence alone cannot trigger walking contact.
- Pursuit cancellation uses native individual halt196fd0 and named SE packed
  path clearing. Exact targets, path bytes/length/cursor, flags, substep, timers,
  partial reacquisition field and unchanged position are reread. No teleport,
  whole-tribe stop or blanket field-zeroing. Dead/corpse updates still forward.
- Separate saved pack and projectile-origin metadata is bounded and parsed
  transactionally. Projectile origin pairs native slot with its generation and
  attacker global identity. Missing/corrupt behavior alongside saved boar tags
  degrades capability, refuses new boars and cancels pursuit. Maps without boars
  need no behavior key. Nested loads reset only at the outer boundary.
- The artwork covers944 actual frames/eight directions/1200 native keys, with
  the existing0.2.3 80PPU scale and tone. The prior7792 rows and11 atlas bytes are
  unchanged; two new2048 pages are appended. An exported staging folder needs
  these two pages/table plus the **exact R5 eleven PNGs**, not a fresh render.
- BZSTAT registry/profile, exact identity/draw/HP/contact/target/cancellation
  observations and400-tick counters are included. `StatEvidence=PerUnit` is the
  development default. Logs and caps are bounded; build/readiness is not output
  acceptance. No audio changes.

## Offline checks and their limits

`tests/boar_r6/Policy.csproj` exercises the actual policy and damage-epoch
classes: peaceful state, same/unrelated/recycled group identities, expiry,
leash, map clock rollback, bounded capacity/pruning, save/load refusal,
nonhuman retaliation, overlapping damage and reset. These are pure decisions,
**not native execution**.

`tests/boar_r6/ProducerShapes.csproj` applies the actual candidate IL manipulators
to the **installed SE2.14.1 producer metadata**. It checks native invocation and
Pre/Post preservation plus actual installed `GameUnit` Marshal offsets. It
caught null-operand and hidden-property startup faults missed by compilation.
RuntimeILReferenceBag is a test-only in-memory bag. This does **not** execute
the producers, Unity Mono, native combat, or hook teardown.

`tools/diagnostics/check_boar_r6_session.py` requires the actual DLL SHA and
preserved session log. Its startup, draw, group and persistence gates fail on
missing observations, mismatches, faults, duplicate fields or another DLL.
Nine synthetic grammar/verdict regressions are not a successful game session.

Candidate build has zero warnings/errors; candidate AbiCheck includes all six
native sites, no errors/warnings. Official currency confirmed SE2.14.1. Native
pristine-entry and SHA guards do not by themselves prove coexistence.

## Remaining promotion gates

1. Execute complete actual-source lifecycle/native forwarding/failure/teardown
   regressions, including dead/corpse progression and the halt's nonzero
   occupancy-refresh branch.
2. Finish damage attribution review. Epoch invalidation protects overlapping
   instrumented same-victim calls, including unknown projectile origins. Direct
   HP mutation inside arbitrary callbacks is not covered by those epochs;
   do not claim that the outer attack necessarily caused its whole HP delta.
3. Establish an atomic/coherent palette/behavior save snapshot, beyond the
   missing/corrupt-key degradation already implemented.
4. Run the bounded BZSTAT session gate on a silent game session. The shared
   headless runner currently refuses for insufficient free physical memory
   (about5GiB available versus7GiB required). Do not bypass that guard or close
   other applications. No game/desktop was controlled for this candidate.
5. Only then prepare a committed-source guarded installer, exact R5 baseline
   verification, whole-install ABI, receipt and rollback. None exists yet forR6.
6. Author tests actual group aggression, peace at a distance, death/cadence,
   art size/facings, desert camel preservation and mixed save/load. L-28-AI and
   C-LAND-03 remain open until that verdict.

Do not install this candidate solely because it builds. Preserve the installed
R5 and all failed probe evidence in the owned ignored work area.

## Provenance and distribution

The AnimalMesh3D boar has a personal-use statement conflicting with its CC BY
metadata. This is an isolated **personal local candidate**, not a distributable
mod or release clearance. Existing original mesh/material/animation source
hashes are in `art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json`; source sources
and original procedural blood/arrow recipes are credited in CREDITS.md.
No new third-party source and no Firefly sprite pixels were imported forR6.
PROVENANCE.json binds the exact recipes, original source plan and staged pages.
