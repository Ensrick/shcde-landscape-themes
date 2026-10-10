# Wildlife animation checklist for Crusader DE

2026-10-10. Scope: grey wolf, deer, stag, brown bear and wild boar.
Parent issue L-28 remains OPEN. Art approval does not mean exported, installed or
accepted in-game. This is the working checklist for the actual game, not a list
of every motion supplied by a model download.

## What the game evidence establishes

[Native artwork audit](native_chart_r2/README.md) and its frozen inventories
identify walking, faster movement, sitting/resting, predator attack artwork and
separate arrow/non-arrow death bands. Deer artwork is gazelles in Crusader DE,
with large horned, medium antlerless and juvenile banks plus grazing/rest/deaths.
Eight interleaved facings are visually confirmed in sampled native groups.
These artwork landmarks are NOT exact executable state boundaries, frame
cadence or a proved mapping of every animation. Approximate atlas ranges must
never become a production frame table without the remaining native audit.

Current candidate carriers: deer/stag -> gazelles; wolf -> hyenas provisionally.
Bear -> lion is a possible carrier, not an approved/mapped implementation. Boar
has no chosen carrier. The current animal runtime only handles deer/hyena, so
bear/boar art availability does not make them selectable/recruitable predators.
Native wolves/dogs and desert animals must remain intact. No SH1DE models used.
Lion artwork/state classification still needs its own audit; do not inherit
wolf/gazelle frame counts for it. A new carrier requires an explicit state list.

## Required common action set

Every unchecked item below remains a production requirement. Current source/
preview/approval coverage is recorded separately in the matrix; none is checked
off merely because a file exists or an offline clip was approved.

- [ ] **Standing idle:** neutral breathing and the native look-around/head-low
  variations actually used by the carrier. No forward-only idle.
- [ ] **Walk:** complete continuous loop, correct foot contact and native speed.
- [ ] **Run / gallop:** fleeing/chasing gait, continuous loop and correct speed.
  Trot/sprint need separate clips only if the selected native states use them.
- [ ] **Lie down:** complete standing-to-ground transition, where native rest
  phases require it; no abrupt pop into the lying pose.
- [ ] **Lying rest:** natural species-specific breathing/settling loop.
- [ ] **Get up:** full ground-to-standing transition, including recovery.
- [ ] **Non-arrow death:** complete fall and settling, then the final corpse.
  Follow the carrier's actual non-arrow death requests; do not assume all causes
  have separate melee/fire animations merely from their names.
- [ ] **Arrow death:** full hit/fall/settle sequence and its arrow-bearing corpse
  where native art calls for this. Arrow position/size must follow the body.
- [ ] **Corpse hold:** stable, grounded final pose for both death routes; correct
  blood/arrow/shadow visibility. No corpse-removal animation is in scope. This is a render state, not
  necessarily another moving clip.

Lie-down/get-up/corpse hold are art segments which may share native groups, not
proof of three extra simulation states. A full clip must cover the exact native
requests, even when the engine does not give that segment a separate name.

## Species/carrier-specific requirements

- [ ] **Grazing:** deer and stag; native gazelle eating/feeding artwork must be
  covered. Complete lower-head, feed and return poses if those frames are used.
- [ ] **Predator attack:** wolf and bear; windup, lunge/swipe/bite, contact and
  recovery. Match every native attack variant the chosen carrier uses.
- [ ] **Boar attack:** needed for the proposed dangerous/hostile boar role, after
  carrier/behavior is defined. The download has no action explicitly named
  attack. Do not rename `wound` to attack without inspecting what it does.
- [ ] **Upright sitting:** wolf/hyena artwork includes sitting. Map those requests
  and prepare an appropriate sitting sequence if required. The approved side-
  lying rest is not evidence that this separate native artwork is covered.
- [ ] **Juvenile/fawn coverage:** native gazelle young have their own artwork,
  including death bands. Supply every requested juvenile action with suitable
  proportions and no adult antlers; prove how native age/sex maps to deer/stag.
  Do not use the current provisional two-entry cosmetic bag as that proof.
  Wolf juvenile animation is NOT required by current audited wolf/hyena artwork;
  do not create pups without new evidence and author direction. Bear/boar young
  likewise have no established requirement. This item applies to gazelle young.
- [ ] **Any observed feeding/corpse-consumption/harvest stages:** classify the
  actual carrier requests. Bear/boar feeding source clips are available, but
  feeding is not yet proved mandatory for their unchosen carriers. Do not invent
  chopped carcass stages, eating states or birthing animations.

## Current coverage — offline only

A = author approved the shown complete offline rest cycle; P = proposed preview
exists; S = source clip exists, not yet prepared/reviewed for this use;
M = missing candidate; V = verify native requirement; — = not currently required.
None of these letters means installed/live accepted. Source names in older
receipts can be superseded by later correction rounds; follow the links below.

| Action | Wolf | Deer | Stag | Bear | Boar |
|---|---|---|---|---|---|
| Standing idle / native variations | P | P | P | P R2;3 clips | P R2; observe/alert |
| Walk | P | P | P | P R2 | P R2 |
| Run / gallop | P | P | P | P R2 | P R2 |
| Lie down | A R16 | A R4 | A R4 | A R1 | A R1 |
| Lying rest | A R16 | A R4 | A R4 | A R1 | A R1 |
| Get up | A R16 | A R4 | A R4 | A R1 | A R1 |
| Grazing / feeding | P; carrier V | P | P | P R2; carrier V | P R2; carrier V |
| Attack | P | — | — | P R2;2 native clips; carrier V | P completion R1 prototype; behavior/carrier V |
| Non-arrow death + corpse | P | P | P | P R2 native fall | P R2 separate Pig Death donor probe |
| Arrow death + corpse | P R1 effects | P R1 effects | P R1 effects | P R1 effects | P R1 effects |
| Upright sit / native sit coverage | A R7; native request V | — | — | P R2; down/idle/rise; carrier V | V |
| Juvenile/sex-native artwork coverage | — no native pup evidence | P fawn R2 full10 actions +arrow; native age V | V adult/juvenile role | — not established | — not established |

Source availability is not completeness: bear has81 native clips at30fps; boar
has11 at60fps. Boar supplies walk, run, trot, alerted, observing, sniffing,
digging feeding, laydown, sleeping, wake up and wound. No action is literally
called attack/death. Quaternius Wolf/Deer/Stag do not supply native sit/lie clips;
our approved rest actions are separate authored adaptations, not found clips.

## Directional export and technical completion — every required action

- [ ] Explicit **eight facings** matching the native direction convention and
  interleaving, including every idle, rest, attack, fall and corpse request.
  Facing angles/order must be proved against native art, not assumed compass IDs.
- [ ] Exact native group/image/alternate-bank mapping; no guessed modulo indices
  or standing-idle substitutions for an unsupported attack/death frame.
- [ ] Match native cadence/action length; source30/60fps is not game playback
  rate. Show the complete action/recovery at intended speed before export.
- [ ] Stable scale, camera, ground anchor, pivot and crop in every facing/state.
- [ ] Grounded paws/body/antlers and stable final corpse; check fractional frames,
  join boundaries and loop closure. No visible slide, stretch, flip or popping.
- [ ] Correct directional shadows for alive, transition and corpse states;
  determine separate native shadow support before baking to avoid double shadows.
- [ ] Cover native normal and `x` alternative artwork independently; their purpose
  is still to be classified, not automatically treated as a color/death variant.
- [ ] Correct render state for arrows/blood and every attached prop; hide them in
  living/other death actions. Frozen inputs, licences and exact output manifest.
- [ ] Placement preview/ghost where the actual animal editor uses one; no native
  carrier accidentally displayed in a custom animal preview.
- [ ] Complete approved native frame table and bounds/pivots/coverage checks.
  Missing entries must keep safe native behavior, but do not count as finished art.

## In-game verification — kept separate from animation approval

- [ ] Native-group/frame/AI-state trace proves each action and every facing;
  current `ANIMALS_FRAME` tracing can collect this when the author tests.
- [ ] Walk, turn, graze/rest, flee and predator chase/attack in actual play.
- [ ] Arrow/non-arrow kills through settled corpse, hunting/consumption where
  applicable; no carrier-frame flash or wrong body/prop. Existing native lifetime
  logic remains; no new corpse-removal animation or mechanic is requested.
- [ ] Young/birth/sex routing and saved identity where the carrier uses them.
- [ ] Greek/desert animals coexist; dropdown affects future placements only.
- [ ] Save map/load Skirmish/save/reload, pooled renderer/slot reuse and map change.
- [ ] Release from frozen sources, dependency/coexistence checks, recorded install
  and rollback; author's corrected-version verdict before closing issues.

Boar remains local personal preview only; conflicting licence terms block public
assets/release. Approval of its motion does not remove that restriction. Bear/
boar root fitting still exceeds the original12cm source bound; keep that FAIL
and its scope visible, rather than using rest approval to waive technical gates.

## Evidence and next priorities

1. Exact carrier/state/facing/alternate/shadow audit, including lion and the boar
   carrier decision. This fixes the real export checklist and frame counts.
2. Bear/boar native-action R2 author review:12 bear and7 boar complete supplied clips, plus a separate full-body Pig Death boar donor candidate. All5260 displayed frames/views replay-checked; approved rest scenes unchanged.
3. Author verdict on shown bear attacks/death and boar donor death; whole-native-motion boar attack prototype now PROPOSED in completion R1/R2; author/native verdict pending.
4. Author review of all five R1 ordinary/arrow death effects; wolf sitting-slot coverage and fawn art.
5. Directional exports/native integration, then author in-game QA.

- [Native art chart](native_chart_r2/README.md), frozen normal/facing inventories.
- [Wolf current approved-rest source](wolf_rest_r16/README.md); historical full
  other-state proposals in [review R2](review_r2/README.md).
- [Deer/stag rest R4](deer_rest_r1/README.md) and its
  [author approval](deer_rest_r1/AUTHOR_APPROVAL_2026-10-09.json).
- [Bear/boar native rest R1](bear_boar_r1/README.md), source/geometry/review receipt
  and [scoped author approval](bear_boar_r1/AUTHOR_APPROVAL_2026-10-09.json).
- [Animal runtime contract](../../runtime/releases/animals_r1/README.md): exact
  frame-table keys and diagnostic limits; PROPOSED, not installed.

Update only the action reviewed/exported/installed/accepted. Retain prior
failure evidence and approvals. Never close L-28 or a child on preview approval
alone; unresolved native/age/alternate/shadow/live conditions remain open.

## Current author direction — 2026-10-09

"Ok, start doing each one and go through the checklist. We don't need to do
corpse removal. We don't need juvenile states for wolves do we? Use as many
pre-made animations as you can."

Use complete native downloaded clips first, preserving original skin/rig/keys.
Custom/retargeted motion only for genuine gaps. Begin bear/boar standing idles,
walking/running; then native feeding, bear attacks/death/sitting and inspection
of boar `wound`. Existing approved rest clips stay untouched. Track candidates
in native_actions_r2 before directional production export or integration.

## Native action batch R2 — prepared2026-10-09, author review PENDING

[Round guide](native_actions_r2/README.md) and [exact receipt](native_actions_r2/REVIEW_RECEIPT.json) record19 intact supplied clips plus1 full-body donor candidate, complete two-angle GIFs/five-phase sheets, exact frame ranges and preserved failures. Bear/boar original87/17 saved actions (including approved rest copies) and body/skin/rest geometry were checked again after reopening; source12cm penetration-bound failures remain recorded. Boar `wound` was viewed and is a standing hit reaction, NOT death/attack. CC0 Pig original Blender supplies a genuine Death omitted by its FBX; isolated full-body retarget preserves original target modes/lengths/skin and source rests. No sprites/install, wolf pups or corpse-removal work. Remaining per-action approval, native/fawn/shadow/routing/live requirements stay unchecked.

## Death effects R1 and darker bear — proposed2026-10-09

Author requests the same ordinary body motion for arrow deaths, with an arrow stuck in the body, and blood splatter on all deaths; darker brown bear. [R1 guide](death_effects_r1/README.md) and exact receipt cover five separate species candidates, ten ordinary/arrow reviews and unchanged original source scenes/rests. Both routes share exact body/contact-root actions and blood; arrow-only visibility differs. Bear fur tint changes head/body albedo via shader, retaining source texture detail and original lighting. All candidates remain PENDING author review; no sprites/native routing/install or issue closure. Alive-state effect suppression and eventual native export must be verified. Boar public-release restriction remains BLOCKED.
## Wolf complete sitting R7 — proposed2026-10-09

[Case guide](wolf_sit_r1/README.md) and frozen receipt: full134-frame sit-down,152-frame calm seated idle and205-frame get-up at30fps; protected R16 side-rest/body and177 original action curves unchanged. Saved skin/support and1955-sample continuity gates pass under unchanged limits. Complete material review, two full-motion views plus four-angle pilots. R6 continuity failure preserved and corrected in separate R7; no issue closure, sprites/export/native integration or install. Author visual approval and actual native sitting-slot requests/cadence/alternate/shadow/live acceptance remain open.
## Complete offline review2026-10-10

Downloads/Byzantine Animals Complete Review R2/index.html groups74 complete videos for five adults plus fawn. New fawn R2 actual ground-controller/contact repair, boar native composite attack prototype, wolf whole Eating and consistent darker bear are proposed.5600 newly rendered phase/views,3867 saved quarter samples and six approved source hashes verified; no native integration/export/install or issue closure. All production checkboxes remain unchecked. See [completion review](completion_r1/README.md), exact receipt and retained failure review.
## Deer foreleg rejection — 2026-10-10

L-28-LEG is OPEN: author reports abrupt front-leg return across deer animations,
specifically Idle and Walk in the review app. R3 corrects only those two adult
deer clips in an isolated before/candidate review. Numeric continuity/contact
gate passes; author motion verdict pending. Other idles/grazing/gallop/falls,
stag/fawn and native integration remain OPEN. Existing R4 resting approvals
remain scoped and their source hashes unchanged. No installed-game claim.
See [incident and current candidate](deer_leg_timing_r1/README.md).
## Adult cervid foreleg scope R2 — 2026-10-10

Author accepts the previously shown R3 deer Idle/Walk; full remaining adult deer/stag correction authorized. R2 app has all11 clips per adult species:16 new candidates and6 exact approved rest clips. Saved source/skin/contact/length/rotation checks,2754 complete frame/views, decoded counts and22 UI selections pass. Old app/media/notes preserved; see deer_leg_timing_r2/README.md and VERIFICATION.json. Motion verdict for the new clips remains PENDING; L-28-LEG stays OPEN, as do fawn/native mapping/export/installed testing and original localized skin risks. No game or desktop changes.
## Author adult foreleg acceptance and bear locomotion R1 — 2026-10-10

Author “Fixed” accepts the16 new adult deer/stag R2 foreleg clips; exact media/source hashes in deer_leg_timing_r2/AUTHOR_APPROVAL_2026-10-10.json. Prior six rest clips retained. Bear Run and Walk accumulated world travel corrected in a separately saved/audited scene;274 quarter samples,140 full frame/views and two decoded/browser-played loops. Updated74-clip app preserves72 other clips and old SHA notes. See bear_inplace_r1/README.md and exact records. Corrected bear author review, native/export/pivots/cadence/shadows/fawn/install/live remain OPEN; no game/desktop or issue closure.
## Current whole offline art acceptance and native behavior — 2026-10-10

Author “Ok, I think everything is all set, we just need proper logic in-game” accepts the current74-clip offline review, including corrected bear locomotion. Exact manifest/media hashes are in docs/research/animal_native_logic_r1/AUTHOR_ART_APPROVAL.json. This supersedes earlier pending offline motion verdicts for these exact clips only; native frame/facing/age/alt/pivot/shadow/cadence/export/install/live gates remain OPEN, as does the boar public-release licence block. Actual SH1DE bear defaults and retained native hunter deer carry documented in the same round. Boar contact/retaliation decision tests pass19 cases but native target-acquisition adapter is not bound. L-28-AI/L-28-HUNT track actual remaining game work; no game/desktop changes or issue closure.
