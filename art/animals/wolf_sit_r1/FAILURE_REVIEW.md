# Wolf upright sit â€” preserved R1 failure, 2026-10-09

L-28 remains OPEN. This is an offline candidate failure, never installed. Author
requested the offered complete sit-down / calm seated rest / get-up sequence.
Approved R16 side-lying rest and all original appearance/motion must survive.

R1 inputs, immutable recipes, source scene, saved candidate, source curves,
original geometry signature, 60 actual four-angle pilot frames, raw joint/skin
landmarks and 1,843 quarter-frame checks remain in work/wolf_sit_r1. Logs are
work/wolf_sit_r1_prepare.log, wolf_sit_r1_pilot.log and wolf_sit_r1_inspect.log.

## Reproduced findings and acceptance matrix

| Finding / requirement | Evidence | Correction / remaining verification |
|---|---|---|
| Tail below ground lifts the animal | SittingIdle root correction .5028835m; lowest original vertex5354 is 82% Tail3. Tail angles inherited from a short-tailed bear. Front paws end .69m above floor after lift. Four-angle sitting pilot visibly floats. HIGH, reproduced. | Do not treat whole-body floor correction as support. Long canine tail must remain behind supported haunches. Bound floor adjustment and inspect actual paw skin. |
| Native bone scales drift during matrix-basis conversion | 1,702/1,843 samples exceed .001 scale tolerance; maximum .0047591. Floor minimum -.0020878m and edge95 maximum1.1684 already pass; neither proves anatomy. MEDIUM, reproduced. | Explicit unit-scale quaternion pose bake, retain existing stricter scale gate. Never relax it to pass. |
| Bear torso raises shoulders beyond canine planted-foot reach | Up to .16105m source-fit paw target error despite no IK stretching. HIGH, reproduced. | Attenuate full donor torso travel and retain planted front endpoints; inspect reach and skin contact separately. |
| Sitting feet/tail orientation | Bear posture is upright with floating arms, not a canine reference. R1 front paws suspended; hind paw orientation unsuitable. HIGH, visual self-review. | World-aligned native standing paw orientation with original joints/skin; separate seated support review. |
| Original scene preservation | All177 original action hashes and all original mesh/UV/weight/rest-bone signatures unchanged. | Repeat after saving/reopening every successor. Includes all approved side-rest/death actions. |
| Complete smooth action, recovery and loop | R1 join vertex maximum <.000001m; complete motion not rendered after failed pilot. | R2 must pass saved checks and complete original30fps review; numeric joins alone not acceptance. |

R2 is a separate successor built again from protected R16, not a modification
of R1 or the approved source. No old source actions are replaced. Keep the donor
body/limb sequence and timing while correcting species-specific support with
targets. Record actual bounds and limitations, and do not declare clinical ROM,
full self-collision or in-game correctness from these checks.

## R2 saved failure and narrower successor

R2 fixes tail direction and unit scale, but actual seated front-paw skin still
stands25.625cm above the floor. The added support gate rejects it. Lowest
vertex828 is 77% LegBL3; unrestricted three-link hind IK puts the hock below
the toes. Floor correction .194493m lifts the whole animal to hide that
incorrect fold. All raw R2 sources/landmarks/audit/pilots retained.

R3 returns to protected R16 and treats the hind limb as thigh/shin to a raised
hock, followed by the original native metatarsal direction and flat paw.
Original limb lengths are used analytically; forward knee guides select the
canine bend side. Any unreachable goal is recorded instead of stretching.
Forepaw support follows the shoulder forward shift while retaining ground
height. Same strict saved audit plus actual front-paw skin support, complete
full-frame and multi-angle visual review remain required.

## R3 descendant/contact failure and R4

Read-only original skin landmarks attribute the new lowest vertex4835 to
LegBLDigit11 (100%). R3 changes the ankle world pose but leaves its toe
descendants at the old donor world poses; toes pull below the ground and
cause a .372952m rest floor lift. Original scene, recipes, landmarks, pilot
and saved audit retained. R4 restores the complete native paw/toe subtree
after the proximal solve, not just the ankle or a visual mask. Canine hip
drop and torso pitch are fitted together, keeping front-shoulder support
reachable and allowing the hind metatarsal to slope forward/down when seated.
The original strict saved mesh gate and paw skin support are unchanged.

## Single-pose probe renderer boundary failure

R5 probe deliberately has one seated idle frame. The unchanged R2 renderer
cached it only as start, then raised KeyError on the missing end at its join
report. No frames/output were written; source remained unchanged. Preserve
work/wolf_sit_r5_probe_pilot.log. R6 renderer caches BOTH boundaries for one
frame, marks all probe output DIAGNOSTIC, and explicitly rejects full rendering
of an incomplete probe. Full-motion source gates are unchanged.

## R6 complete-cycle continuity failure and R7 correction

R6 passes the saved skin/support audit and its complete material renders, but
fails the additional unchanged slow-action continuity gate: get-up LegBL1 turns
5.042071 degrees in one quarter-frame (limit below5), and the seated loop differs
by0.106342mm at the skin endpoint (limit below0.01mm). The zero-ended canine
additive layer does not make the underlying bear breathing endpoints identical.
This is a reproduced full-motion defect, not a source preservation failure.
Preserve work/wolf_sit_r6/continuity.json and the complete R6 review bank.

R7 reads that exact saved candidate, replaces only its six candidate actions,
closes the final24 seated frames gradually to the exact first full pose, and
retimes the complete177-frame get-up to205 frames. Its initial16 full poses ease
into the exact seated end. No body, rest skeleton, materials or177 protected
source actions change. Recompute floor support from actual skin after baking;
rerun the SAME quarter-frame thresholds without relaxing limits. Saved source,
pose appearance, support, joins and continuity remain distinct gates. The author
must still review the complete candidate; no issue is closed or game installed.

## Reproduction cache commit-byte gate

The first scoped art commit dd5e972 normalized the CRLF historical metadata to
LF because its -text attribute was committed after whole-file blobs were made.
Git blob SHA2653489e5767fb745dc0910c4d8ff47adb6b3856e77de253c32fd27571133bf1
therefore failed the pinned source SHA39d2623d94ad8c93c598b9f97f52b9f61e24ae094d47ac0eac4d10c0bb78320d.
The untouched working source is retained; re-commit that exact cache after the
attribute is active. Verify actual Git blob bytes, not just working files or
text diffs. This affects reproduction metadata only, not model/motion output.
