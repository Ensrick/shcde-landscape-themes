# Animal death effects and darker brown bear — R1

Author direction, 2026-10-09: "For the arrow death you can use the same death
but with an arrow stuck in it. And make sure all deaths have blood splatter."
"Also, if you can, make the bear a darker brown."

Status: **PROPOSED offline review; author verdict pending.** No production
sprites, runtime changes, installation or in-game acceptance. L-28/L-28-ANIM
and main C-LAND-03 remain open. Existing source-contact-bound failures and
native carrier/facing/alternate/shadow/juvenile gaps are not waived.

## Scope and protected sources

Five species: wolf, deer, stag, bear and boar. Use the approved wolf R16 and
deer/stag R4 source scenes, bear native-action R2 and boar complete Pig Death
donor R3. Original source scenes, original rig/rest/skin/UV/mesh and every
existing action remain intact. Existing approved rests stay untouched.

Both death routes select the **same original body and contact-root actions**,
not merely similar poses or a renamed hit reaction. Wolf uses its full
DeathComplete including tail settling; stag retains its antler-clearance finish.
Boar uses the complete CC0 Pig Death adaptation, not its standing `wound` clip.
No corpse-removal action or new lifetime behavior. Final corpse hold remains.

New original geometry is limited to a wooden arrow with crossed feather fins
and ground splatter. A thorax surface raycast locates the entry. Convert this
posed world point into the existing chest bone's bind space, then rigidly skin
the arrow to that bone. Compare both chest sides through the full action and
choose the side which clears the ground. A rigid attachment can still drift
slightly against multi-bone skin; report the measured surface distance and
inspect all views instead of claiming an anatomical pass from parenting alone.

Blood is a dark red irregular ground pool with eleven scattered droplets,
anchored beneath the final chest. It appears during the fall and reaches its
final extent near the end. Both deaths share the same blood timing/geometry.
Legacy wolf arrow/pool objects are retained but hidden in these new candidates.
Alive states must explicitly hide both new effects; ordinary death hides the
new arrow; arrow death shows it. This is an offline state contract, not yet a
native runtime implementation.

Bear fur changes only on original body/head materials Material_003 and
Material_001: multiply original albedo by linear RGB (0.48, 0.34, 0.24). Original
image maps, UVs, normals, teeth, roughness, lighting and motion remain intact.
The matched current/darker comparison uses identical pose, camera and lights.
The tint is a candidate until the author sees and approves it.

## Reproduction and verification

Use headless Blender 5.2 with `--disable-autoexec --python-exit-code 1 -t 2`.
All helper bytes are LF, registered and hashed before execution:

1. `tools/animal_death_effects_r1_inventory.py`: inspect actual five sources,
   rigs/bones/material links/actions and save read-only inventory.
2. `tools/animal_death_effects_r1_prepare.py`: new candidate files under
   `work/animal_death_effects_r1`, source hash and protected original geometry/
   action signatures, arrow entry/contact trials and material settings.
3. `tools/animal_death_effects_r1_render.py -- --pilot`: reopen exact saved
   candidates, recheck protected geometry/actions/source bytes, quarter-frame
   visible body/arrow/blood floor and full four-direction camera envelope.
   Five-phase four-view pilot precedes complete two-view renders.
4. Same renderer with `-- --animals wolf deer stag bear boar` (no `--pilot`):
   every wolf/deer/stag/bear source frame;
   boar every second 60fps frame plus terminal frame66, presented at30fps.
   Original body motion is identical between routes. No production scale claimed.
5. `tools/animal_death_effects_r1_package.py`: full GIFs with labelled final
   corpse holds and five-phase sheets, actual decoded GIF timing/frame counts,
   raw image hashes/alpha bounds and matched bear comparison. Review location:
   Downloads / Byzantine Animal Deaths R1 / index.html.

Receipts list the actual completed checks. A floor/protection/crop pass does not
prove species anatomy, native timing/state coverage or author acceptance. Keep
failed probes/logs and create a numbered successor instead of editing a recipe
which has already produced evidence. Never overwrite earlier review banks.

## Provenance and remaining work

Use only already registered animal sources/maps. Bear WildMesh3D CC BY4.0;
realistic wolf/deer sources retain their recorded noncommercial restrictions;
Quaternius animation donors CC0. AnimalMesh3D boar source has conflicting terms:
local personal previews only, public redistribution/release BLOCKED. Arrow and
blood meshes are original scripted project art; public art licensing remains
the owner's decision. No unverified external arrow/blood bitmap used.

Author review of effects/tint and complete actions precedes export. Boar attack,
wolf upright sitting, gazelle young/sex routing, carrier choices and exact native
eight-direction/alternate/shadow/frame/cadence mapping remain open. Follow the
[working checklist](../ANIMATION_CHECKLIST.md); no preview closes an issue.

## Actual inspection scope

Agent inspected all ten four-angle five-phase sheets (ordinary and arrow routes) plus both matched bear color angles. Original motion stays a source candidate, not newly anatomically certified. Maximum half-frame absolute entry-to-skin distance is about1.5cm wolf,1.6cm deer/stag,8.3cm bear and6.9cm boar; this measures proximity, not signed inside/outside penetration. Single-bone rigid arrow versus blended torso skin needs author visual review. Four directions are pilot views, not proof of native eight-facing indices.
