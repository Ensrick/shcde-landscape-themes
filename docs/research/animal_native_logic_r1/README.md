# Wildlife native integration R1 — 2026-10-10

**HUNTER SECTION SUPERSEDED by author/native audit R2:** see
[../animal_native_logic_r2/README.md](../animal_native_logic_r2/README.md). R1
mislabeled the smaller other-prey/goat carcass as gazelle and proposed an
unnecessary carry adapter. Native type44 already selects the deer sequence for
both Greek deer/stag variants. Bear data and pure boar kernel remain valid.

**OBSERVED research / PROPOSED behavior kernel. Not installed.** The author
accepts the current offline animal art: “Ok, I think everything is all set, we
just need proper logic in-game.” Exact current 74 media hashes are recorded in
[AUTHOR_ART_APPROVAL.json](AUTHOR_ART_APPROVAL.json). This does not approve native
frame routing, movement cadence, pivots, age, shadow handling or live gameplay.
The boar asset's existing public-distribution restriction is unchanged.

## Actual SH1:DE bear defaults

Extracted read-only from the installed **StrongholdDE.dll**, independently linked
to the installed managed enums and native sprite-bank table. Full source hashes,
table addresses, initialization/damage instructions and all incoming/outgoing
melee entries: [SH1_BEAR_STATS.json](SH1_BEAR_STATS.json).

| Property | Bear native value | Meaning / comparison |
|---|---:|---|
| Maximum health | 20,000 | Archer 10,000; Maceman 15,000; Swordsman 30,000 |
| Normal melee damage | 100 | Same base table amount as a Swordsman; exceptions retained in JSON |
| Arrow damage received | 15,000 | Two unmodified ordinary arrow applications to kill |
| Bolt damage received | 15,000 | Two unmodified ordinary bolt applications to kill |
| Movement delay | 1 | Same default delay as Archer, Spearman and Maceman; lower means faster |

These are engine integers, **not UI health, damage per animated swipe, or DPS**.
Damage modifiers, actual attack cadence, special projectiles and path movement
remain separate. Native damage passes through a modifier function after table
lookup; these numbers are the unmodified defaults, not a live battle result.

Critical identity trap: **SH1DE Bear=47 / Wolf=45**, while **SHCDE Camel=47 /
Lion=45**. The bear's SH1 sprite bank is94; the wolf's is92. No cross-game numeric
enum copying and no type-wide camel/lion/hyena stat replacement.

The installed SH1 help entry `StreamingAssets/Help/st105_bear_cave.html` describes
bears breeding in caves, usually peaceful, becoming dangerous when angered.
This is native behavior context, not evidence for any particular combat number.
No SH1 animal model has been imported or used to replace the approved bear.

Reproduce with installed game roots supplied as arguments:

```text
dotnet run --project tests/animal_native_logic_r1/Bindings.csproj -p:GameDir=<SHCDE> -- <SH1DE> <SHCDE> <new-bindings.json>
python tools/sh1_bear_stats_r1_extract.py --game <SH1DE> --managed-evidence <new-bindings.json> --output <new-stats.json>
```

The extractor reads files through PE parsing/disassembly; it never loads the
native library or calls an export. Existing evidence is never overwritten. A
changed binary needs a new audit; these table RVAs are **offline observations,
not authorized runtime offsets**. Python pefile2024.8.26 and capstone5.0.9 are in
ignored `work/animal_native_logic_r1/deps`; install those pinned versions there
when reproducing. They are tooling, not packaged game dependencies.

## Hunter carry evidence and implementation contract

Crusader DE itself contains both complete native body-hunter sequences:

| Artwork | Atlas indices, zero based | Frames | Facings |
|---|---|---:|---:|
| Original brown deer carried over shoulders | 256–383 | 16 each | 8 |
| Crusader gazelle carried over shoulders | 1672–1799 | 16 each | 8 |

The observed sequence is `start + frame*8 + facing`. Renderer images are atlas
index+1. Facing indices have been observed visually; compass names and native
simulation timing have not been inferred. Each native frame's stored pivot is
preserved, including its embedded native shadow. Private preview:
`Downloads/Byzantine Hunter Carry Review R4/index.html`. It shows both cycles at
2× nearest-neighbour magnification and illustrative100ms/frame. No AI imagery,
resizing distortion or game install. [HUNTER_RECEIPT.json](HUNTER_RECEIPT.json)
records all256 input frame hashes, pivots and output hashes.

SH1DE also has the original carry band. All128 corresponding frames were
compared; **zero are decoded-pixel identical across the two games**. Similar
appearance/bank layout must not be described as identical bytes. The shown
preview uses **only the hunter pixels already in Crusader DE**.

For actual integration, remember what **that hunter actually picked up**, using
stable hunter and corpse global identities plus the animal's saved species.
Switch only that hunter's carry band while carrying a Greek deer/stag, preserving
current phase/facing and using the destination frame's pivot. The native hunter
animation draw, meat production and dropoff must otherwise continue unchanged.
Native/gazelle hunts keep gazelle art; this must work on a mixed map. Persist a
confirmed in-flight carry record across saves and clear at successful dropoff,
hunter deletion, load/reset or identity mismatch.

Installed SE2.14.1 has `OnUnitHunterQueryTarget`, `OnHunterPickUpMeat` and
`OnHunterDropOffMeat`, plus existing per-renderer/native identity machinery.
**A query is merely a candidate, not proof of the chosen corpse.** Pickup exposes
only Hunter UnitId. Audit the native corpse reference at the pickup instruction
before binding; never remember the last queried animal and assume it was picked
up. Unknown identity must retain native art with a bounded diagnostic.

## Boar behavior contract

The author requests wolf-like packs, with much less aggression: attack peasants
and soldiers only when they physically walk into the boars, or retaliate when
attacked. Native wolf-style broad nearest-target acquisition is forbidden.

The separate [BoarContactPolicy.cs](../../../runtime/prototypes/animal_native_logic_r1/BoarContactPolicy.cs)
implements a **tested decision kernel**, not a hooked game controller:

- Native roaming/grouping can remain pack-like. Idle/feeding/rest remain peaceful.
- Acquire a living, reachable worker or soldier only on actual body overlap.
  Nearby presence is insufficient; walls, buildings and other wildlife are not
  proximity targets. Do not enable unrestricted `AttackNearestUnit` as a shortcut.
- After confirmed positive damage, retaliate against that exact live attacker.
  Use a bounded time and chase leash; leaving the leash/death/expiration releases
  the attacker without redirecting onto unrelated bystanders. Initial duration
  and distance need live tuning; no arbitrary seconds/tiles have been installed.
- Deterministic target ordering; no client wall-clock/random behavior. Separate
  boars/packs cannot inherit another's attack state. No global population changes.
- Disable, deletion, map transition and recycled slots clear transient targets.
  Only saved, explicitly tagged boars are eligible; native wildlife stays native.

`dotnet run --project tests/animal_native_logic_r1/Policy.csproj` passes19 cases,
including close contact versus ordinary proximity, cancelled damage, unreachable
or dead victims, expiry/leash, deterministic ordering, duplicate identities,
slot recycling, unrelated packs and map reset. The test adapter supplies body
overlap/reachability; it **does not prove native collision or target acquisition**.

## Native binding audit and next executable work

Installed source/binary metadata evidence is [BINDINGS.json](BINDINGS.json):
SE2.14.1 hash matches the prior reviewed dependency. Named public APIs include
per-unit health, per-tribe aggression and targeted commands; melee/projectile
damage events include attacker/defender identities. SE's extended projectile
damage event is Pre-only: observe subsequent actual health change before treating
cancelled/zero/modified damage as successful retaliation. Native tribe identity
must be validated independently of its pooled numeric slot.

The existing frozen `runtime/releases/animals_r1` **is still uninstalled**, lacks
`frames.tsv`, handles only gazelle/hyena visual records and changes no stats/orders.
The canonical predator update can acquire its own target without issuing the
public targeted-order event. Merely listening to that event or setting a peaceful
flag is therefore **not verified to suppress native aggression**. Do not install
a policy that the native update can bypass.

Next work, in dependency order:

1. Create successor release with explicit Species and stable native unit/tribe
   IDs; keep old metadata loader transactional. Capture newly born animals' style
   from their parent/pack identity, not the editor's current palette selection.
2. Audit carrier for bear/boar (Lion is a proposed reactive-animal candidate, not
   confirmed). No existing bear/boar enum is exposed in SHCDE; old `MAPPER_BEAR`
   name is not proof that a native bear implementation still exists.
3. Add a guarded per-instance **predator target-acquisition decision** interception
   and authoritative simulation tick callback. Prove native automatic attacks
   cannot bypass the contact policy. Preserve vanilla forwarding for all untagged
   units and restore hooks cleanly on disabled/missing dependency/initialization
   failure. Prefer named SE extension; raw offsets require reviewed native audit.
4. Add per-record bear HP/speed and incoming/outgoing damage overrides from the
   SH1 data. Preserve loaded current health rather than healing at every load.
   Do not transplant an entire SH1 matrix onto Crusader's different unit IDs.
   New Crusader-specific matchups need explicit baseline policy/configuration.
5. Export approved animal art to **actual carrier action/facing/age/alt/shadow
   frame requirements**, rather than generic loops or guessed modulo mapping.
   Bind hunter carry species at confirmed pickup, preserve death/corpse/hunting.
6. Build, audit actual dependency ABI and production activation, commit, version,
   committed-source install with rollback. Author tests mixed-map spawning,
   save/load/birth, carry/dropoff, bear combat and boar contact/retaliation. Parent
   L-28 and its gameplay issues stay OPEN until that installed test passes.

## Preview failures retained

V1's guessed fixed canvas clipped the stored pivot extent and correctly stopped.
V2 still clipped two deer frames by1–3px. All256 extents were then measured:
top220px / bottom58px / left120px / right106px at2× zoom. V3 passed all crop gates,
then rejected an unsupported cross-game exact-pixel assumption. V4 preserves
the measured canvas and reports the observed0/128 cross-game hash agreement.
No frame was warped, cut, repainted or replaced to force a pass. Frozen V1–V3
recipes and [HUNTER_FAILED_CANVAS.json](HUNTER_FAILED_CANVAS.json) are retained.

Single-agent self-review by Astra, not independent review. Current approval,
extraction and pure policy results do not close any native/gameplay issue.
