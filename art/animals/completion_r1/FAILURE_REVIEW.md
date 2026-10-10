# Fawn ground contact and diagnostic review — 2026-10-10

Requirement: a complete juvenile animal action set with natural grounded rest
and corpses, preserving the approved adult source. Parent issues remain OPEN.

## Failure and cause

R1 used `max(0, required_floor_lift)` from a zero root translation for each
derived action. That catches penetration but discards the **negative** root
translation in the approved adult lying controller. The actual saved fawn
LyingIdle minimum skin height was **0.3877881467m**. It floated despite passing
the inadequate one-sided floor check. All R1 inputs, native scene, renders and
saved audit are retained under work/animal_completion_r1. No game file changed.

The source adult geometry/actions/controllers are not faulty or modified by
this failure. The derivative recipe failed to preserve one controller component.

## Correction and verification

`animal_completion_r2_fawn_ground.py` evaluates the actual original approved
ground action at every quarter-frame and scales its translation by the same58%
as the juvenile character. It then adds only the extra needed floor clearance.
Whole body/head actions, original geometry/UVs/weights/rest bones and materials
are preserved. Both deaths retain their existing body action and chest-bound
arrow; the blood location is recomputed from the corrected final chest pose.

New R2 preparation, reopened audit and render checks require both:

- no actual skinned point below−0.0041m;
- every lying-rest sample and final corpse has its lowest actual body point
  at or below0.025m. Blood planes cannot satisfy this check for a floating body.

The R1 saved body test reproduces the red case38.78cm; R2 must pass unchanged
new contact limits before its media replace R1. This only verifies local art
contact. Native mapping/export/live acceptance remain separate and OPEN.

## Additional audit correction

Raw `Quaternion.rotation_difference().angle` reported approximately360degrees
for sign-opposite quaternion representations of the same orientation. That was
a diagnostic defect, not a360degree motion. Frozen `angles_v2` tests q and−q
as exactly the same rotation and preserves a real180degree difference. R2 audit
uses `2*acos(abs(normalized_dot))`. R1 raw metrics are retained but superseded
for angular interpretation. No action, anatomy or acceptance limit is relaxed.

## Preventing recurrence

Never infer support from no-penetration alone. Preserve source object/root
controllers when creating scaled variants; positive-only ground lifts are not
a replacement for their whole original motion. Inspect fractional-frame actual
skin and attachments after reopening the saved scene, retain complete source
recovery, require species-appropriate ground contacts, and review the complete
result visually before exporting. Scope geometric numeric checks narrowly:
they do not certify anatomy, gameplay cadence, shadows or author approval.

## Missing media and package preflight

The first executed package assumed a realistic-wolf Eating GIF that did not
exist and stopped after encoding32 clips; its partial folder/log remain retained.
The current complete source action was rendered from the preserved realistic
model instead. The final frozen package audits all47 existing media paths and
all four new manifests **before** creating outputs or encoding. A missing path
blocks the transaction; source-library availability never counts as existing
review media. Full frame decoding/count verification is unchanged.

An unanchored preflight code-marker extraction matched its own string literal.
That syntax failure was caught before packaging mutation; the exact executed
AST expression now uses whole-line anchors and passes against the actual helper
file. No malformed extraction was silently retried with the same frozen recipe.
