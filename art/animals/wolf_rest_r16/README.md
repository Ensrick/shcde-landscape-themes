# Wolf upright neck and head correction R16 — 2026-10-09

L-28 OPEN. Current PROPOSED candidate: work/wolf_rest_r16/wolf_rest_r16.blend.
Author report on R14: “Have it's head upright a bit it's neck is on the ground
right now, head is up, both head and neck.” Preserve the paw-facing direction,
side-lying body, limbs, contact root, skin, weights, materials and source clips.
R14 preservation source SHAa49d00860f787f486034aea9c19e4cf06ed5e43c2a8b35a481f4b0f77cf4bfab.
No installed failure: R14 was an offline proposed review, never installed.

## Acceptance matrix and failure analysis

| Requirement | Check | Verdict |
|---|---|---|
| BOTH neck and head lifted | Actual neck weighted surface p10/mean/min, cervical inclinations, head height; same-angle rendered comparison | Author review required |
| Face in paw direction | Saved horizontal head/ankle vectors | Check separately from elevation |
| Keep settled body and legs | Every original action curve;63 saved world-pose phases outside neck descendants | Exact preservation required |
| Original mesh, UV, rig and weights | Saved baseline/candidate signatures | No model remodel |
| Complete smooth descent/rest/rise | Hemisphere-continuous rotation keys, original1595 quarter-frame geometry gate and full source30fps reviews | No missing recovery or key flips |
| Source licences and local scope | Existing credited exact WildMesh and Quaternius inputs, registered immutable recipes | No new assets/export/install |

Self-review: R14 measured head direction and height, while preserving the original
neck inclination. That did not test the author's neck silhouette or resting
neck surface. A floor clearance pass is also not an upright neck check. Keep R14
and its review/hash receipts intact; do not relabel the previous pass as neck
acceptance. This is a scoped anatomical-target correction, not a new library clip.

## Correction

From protected R14, copy3 complete rest actions. Change only Neck1/Neck2/Neck3/
Head quaternion rotation channels. Original poses retained under BEFORE_R16_.
Aim the three native-length neck segments toward82/82/75 degrees above the
horizontal, retaining each segment's existing horizontal heading and roll;
raise head/muzzle direction to15 degrees above horizontal. These are authoring
targets for THIS rest, not universal canine ROM limits. Preserve local positions,
scales and original bone lengths. Existing global yaw stays unchanged. Smooth
full-action overlay weights enter over61 descent frames, leave over65 rise frames.
Use hemisphere-continuous quaternion keys to avoid the retained R13 flip.

The audit compares R14 and saved R16 neck mesh vertices weighted at least65 percent
to Neck1/2/3; reject an empty selection. Record skin10th-percentile, minimum and
mean height independently of the head's bone height. Rest phase targets require
head rise >3cm and neck-surface p10 rise >1cm and all3 neck inclinations >70deg.
Report the original failed/rejected silhouette separately from these candidate
thresholds. Skin floor/scale/stretch uses the prior1595 quarter-frame checks.
This is not full self-collision or clinical ROM certification. Visual body,
neck/chest transition and muzzle review remains necessary from multiple angles.

## Reproduction and evidence

Use exact registered source assets, protected R14 scene and Blender5.2 headless.
Run tools/wolf_rest_neck_r16.py (no yaw argument; R14 already has the turn).
Run tools/audit_wolf_neck_r16.py, then tools/audit_wolf_rest_r1.py -- --scene
work/wolf_rest_r16/wolf_rest_r16.blend. The existing registered material renderer
render_animal_reviews_r2.py -- --animal wolf --scene <candidate> --clips
LieDown LyingIdle Rise renders full source30fps sequences. For --pilot use a
byte-identical separate copy work/wolf_rest_r16_pilot/wolf_rest_r16_pilot.blend
so its numbered PNGs cannot overwrite full-action frames. Package with existing
preview_animal_reviews_r3.py, --pilot only for the pilot directory. Record actual
scene, recipe, review and private-copy byte hashes. Do not infer GIF playback
from its first displayed frame; inspect all full-action frame boards as well.

Existing WildMesh wolf BY-NC4.0 model, WildMesh bear BY4.0 full donor motions and
Quaternius CC0 standing motions remain credited, verified inputs. No new model,
image or motion imported. Original overlay/audit recipes by Astra (ChatGPT
Codex), public project licence undecided. See ../downloads_r2/source_receipts.json
and previous rounds' provenance. No game or desktop use. Deer/stag lying/rest/
rise and native animal integration remain next/open, no scope expansion here.

## Review comparison and new safeguards

preview_wolf_neck_r17.py assembles unmodified512px material-render frames from
R14/R16 at the same4 cameras, scale and resting phase, plus labels. Earlier
comparison helper R16 refused before writing because .594 from Blender is stored
as .59399998, not exactly the decimal Python literal. Keep that helper frozen;
R17 checks before/after scale for exact identity and uses1e-7 only for calibration
against the requested decimal value. No relaxed mismatch between the two images.
Frame hashes, camera fields and comparison hash are recorded. No AI image editing.
Source geometry never changes to improve the review. Numerical checks do not
certify canine anatomy; the author decides whether the complete result looks right.

## Observed saved checks

174 original actions checked; only4 neck/head rotations in3 rest actions differ.
63 whole-body sample matrices remain exactly unchanged outside actual neck
descendants. Rest head rises5.47–5.48cm;99 neck-skin vertices have p10 surface
rise5.86–6.00cm; head/paw horizontal direction is preserved.1595 quarter-frame
skin samples pass the original floor, scale and stretch limits. These results
are diagnostic and proposed, not author acceptance or in-game certification.
