# Boar native adapter review R2

State: **PROPOSED research, boar placement disabled.** Independent reviewer:
Astra's `boar_native_audit` agent. This does not claim completed behavior or
authorize additional native writes. Deer/stag/wolf/bear installation is separate.

Reproduce `tools/animal_export_r2_boar_audit.py --native <CrusaderDE.dll>
--output <new-receipt.json>`; the exact binary hash, table87 identity and native
instructions are guarded. Output is a local research receipt. No library is
loaded, no game is launched and no runtime detour is installed.

## Production paths and why two filters are insufficient

1. Hyena typed update0x156dc0 state0 calls autonomous search0x190780, then attack
   setup0x181240. Search resets/fills shared candidate scratch storage. Setup
   writes pursuit target/global identity and state207.
2. In state207, typed update validates the saved target identity and calls
   path setup0x196280. It does not revisit attack setup. Rejecting this call
   returns failure but does not establish cancellation of an existing path.
3. Before the typed update, generic unit update0x182b00 calls common melee
   acquisition0x195170. This independently assigns combat target/global
   identity, sets state106 and can assign reciprocal combat targets to the
   other unit. Thus an attack-setup/pursuit filter alone misses another route.
4. Melee candidate query0x188a20 uses the spatial occupancy list and checks
   height/faction/native validity. Its caller explores up to24 neighboring
   candidate cells. This is native melee acquisition/reach, not a verified
   physical body-overlap predicate. Arbitrary distance or same map tile
   must not be renamed "confirmed contact."

## Available verified attribution

The generic melee path calls0x199110, which directly subtracts effective damage
from the victim's HP. SE wraps this with OnUnitTakeMeleeDamage Pre/Post.
Snapshot the boar's global identity and HP in Pre, then require the identical
global identity and a positive HP reduction in Post before recording the living
attacker. Positive event.Damage or an intended native target alone is insufficient
because other hooks may cancel/change it. Maintain nested call scopes.

ProjectileEx is raised only in Pre inside the damage function; it exposes the
attacker but does not alone confirm final HP loss. A future adapter must correlate
it to the outer projectile-damage Post event and identical victim/projectile,
then check real HP loss. Do not treat a collision-only projectile event as a hit.

## Required integration gates

- Per-instance boar records: native87, Greek flag, boar variant2, stable global
  identity, save/load and offspring identity. Filter only those records; ordinary
  hyenas/wolves must execute their original native paths.
- Establish actual physical contact from the native movement/occupancy geometry
  and explain its limits. No renderer or Unity-frame collision surrogate.
- Audit/filter all three acquisition and continuation paths above, including
  reciprocal target bookkeeping and existing movement cancellation.
- Use an authoritative simulation clock for retaliation timeout and a bounded
  origin-relative chase leash. Preserve resets, recycled IDs, deaths and paused
  simulation; no Unity real-time timeout.
- Refuse conflicts, changed native bytes and incomplete hooks before permitting
  the editor's camel-slot interception. Dispose cleanly and verify rollback.
- Execute native-adapter lifecycle/target tests with disclosed stub boundaries
  and obtain the author's live verdict before closing the issue.

The existing19-case BoarContactPolicy suite remains useful for decisions, but it
does not prove any of these native production boundaries. No implementation is
promoted from this review; the source code exposes no verified per-unit stop or
actual-overlap API yet. A tribe-wide Stop command is excluded because a boar and
a wolf/hyena may share tribe membership.
