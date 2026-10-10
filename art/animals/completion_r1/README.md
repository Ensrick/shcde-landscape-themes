# Wildlife completion review R1 — 2026-10-10

Author: “Approved, keep going until you can show me everything in a preview”;
“I have to go, so try your best to wrap up the animals.”

This round completes an **offline review package**, not a game-ready release.
It preserves the original approved wolf R16 side rest and R7 upright sit,
deer/stag R4 rests, and bear/boar R1 rests. No game, desktop, installation or
production sprite work is authorized by this review completion claim.

Local portable review: Downloads/**Byzantine Animals Complete Review R2/index.html**.
Choose a species and action. Videos contain the complete two-view motion, not
one-second snippets. Exact scene/recipe/source-image/video hashes and decoded
frame counts are in REVIEW_RECEIPT.json and the review package manifest.

Final evidence: **74 complete decoded videos**, **5600 new rendered phase/views**,
**3867 saved quarter-frame body samples** and all74 gallery selections checked
using the actual page script. Total video size7,979,269bytes. All six approved
original native scene hashes are unchanged. Review zoom varies by source; the
overview is not a same-scale comparison of final in-game animal sizes.

## Candidates added

| Candidate | Whole-motion source | Changes | Verdict |
|---|---|---|---|
| Fawn R2 | Current antlerless deer scene: seven complete Quaternius-transferred actions plus approved three-part deer rest | 58% uniform character scale; constant 10% larger relative head; original albedo retained beneath torso-only procedural cream spots; original approved ground controller scaled; arrow follows chest binding; ground splatter refitted and scaled | PROPOSED; needs author review and native juvenile/sex routing; failed floating R1 excluded |
| Boar attack | Same rig's whole observing, run and sniffing poses | Short run/forward tusk-lift/recovery composite, 109 source frames at60fps; source `wound` deliberately not used | PROPOSED prototype; attack convincingness and carrier/behavior undecided |
| Darker bear complete actions | Exact supplied whole native actions and approved lying rest | Existing R1 darker-brown material, current texture maps retained; full action cameras/framing | PROPOSED material review; previously approved rest motion is preserved |

Fawn review covers Idle, Idle_2, Idle_Headlow, Walk, Gallop, Eating,
LieDown, LyingIdle, Rise, Death and ArrowDeath. Death routes use the **same**
whole fall, with blood on both and an arrow only on the arrow route. Preview
corpse holds are not a new corpse-removal animation. No juvenile wolves, bears
or boars were created.

The consolidated adult previews include idle variations, walk/run, feeding,
rests, required predator attacks, wolf upright sitting, and both deaths.
Boar rest is the original **complete rest-cycle video**, not guessed separate
filenames. Old rejected/superseded rest and death videos are excluded.

## Checks and limitations

New saved-scene checks reopen both candidates and compare every original action
signature, mesh topology, UVs, skin weights and rest skeleton. Quarter-frame
actual skinned surfaces are checked for floor penetration. The fawn arrow's
entry is compared against the evaluated torso surface through the entire death.
Full motion is framed before rendering; both reviewed views include the final
source frame. Encoded videos are fully decoded and counted, including preview
corpse holds. Rendered movement is not interpolated or painted in 2D.

R1 fawn rest floated38.78cm: its positive-only lift had discarded the approved
source's negative ground translation. The failed native scene/media/receipt
remain preserved. **Only corrected R2 fawn** appears in the complete review.
R2 requires actual lowest body contact within2.5cm for every resting phase and
the final corpse, independently of blood/props. Preparation measures4.94–9.86mm
for lying rest. See [failure review](FAILURE_REVIEW.md).

The original12cm source-root-fitting gate is **not waived**. The fawn Death
requires approximately12.61cm correction and therefore retains **FAIL_RETAINED**;
the corrected-ground preview passing does not make it a production-ready action.
R2 also records full absolute parent excursions; its roughly38cm downward rest
controller is inherited whole source motion, distinct from corrective upward
lift. Its generic bound flags are retained for explicit classification at the
production stage, not silently treated as another approved gate.
Earlier bear/boar source-bound failures likewise remain in their original receipts.
Temporal step/rotation measurements are diagnostics, not proof of anatomical
correctness or native game cadence. The author must still review the motion.

Exact native state/frame/cadence/facing/alternate/shadow/juvenile mapping, bear
and boar carriers, all eight facing exports, runtime integration, installation
and corrected-version live acceptance remain **OPEN** in L-28/L-28-ANIM and
main C-LAND-03. Do not close those issues because this preview exists.

## Reproduction and provenance

Frozen original recipes by Astra (ChatGPT Codex), directed by the author:

1. `tools/animal_completion_r1_prepare.py --animal boarattack` and `--animal fawn`,
   then **`tools/animal_completion_r2_fawn_ground.py`** to preserve source contact.
2. R1 renderer for boarattack/bear; **`tools/animal_completion_r2_render.py --animal fawn`**;
   `--pilot` produces four-angle phase checks first. Use headless Blender5.2,
   `--disable-autoexec --python-exit-code 1 -t 2`, and `--` before script arguments.
3. **`tools/animal_completion_r2_audit.py`** reopens current saved candidates.
4. **`tools/animal_completion_r2_package_v3.py`** composes exact existing/new review
   frames and encodes portable MP4s. Python/Pillow and imageio-ffmpeg0.6.0 are
   required; encoder exact version/hash is recorded, not redistributed.

Each output directory is immutable; reproduce into a separate isolated checkout
with the required original privately held source scenes/materials and pinned
existing review GIFs. Register each frozen helper's exact bytes in
docs/assets/landscape_assets.json and CREDITS.md **before execution**. Helpers
use the actual provenance gate. Do not edit an executed recipe or overwrite a
source/candidate directory; create a successor and retain failures instead.

Sources remain credited under their original terms: WildMesh deer/wolf
CC BY-NC4.0, WildMesh bear CC BY4.0, Quaternius CC0. The AnimalMesh3D boar's
conflicting terms restrict this work to **local personal previews only**; public
asset sharing/release is BLOCKED. No new third-party art is imported. Public
licensing of original project recipes/art remains UNDECIDED.

## Review of the process

The R1 packager assumed separate boar rest filenames. Inventory preflight caught
their absence **before execution**; R2 preserves the real complete-cycle file.
R3 adds every displayed new-action frame to dense contact sheets for self-review.
R1/R2 frozen recipes are retained; they are not release recipes. This correction
does not alter motion, rendered animal pixels or author-approved inputs.

The first executed package stopped when its source list assumed an existing
realistic-wolf Feeding GIF. The whole source Eating action exists but had not
been rendered. The failed partial package and log are retained, not overwritten.
`animal_completion_r2_wolf_feeding_render.py` renders the current realistic body
and complete Eating action; it does not substitute old CC0 wolf geometry.
The final package first inventories **all47 existing media inputs** and four
new render manifests before creating output. Its actual-file marker extraction
is anchored to whole source lines to avoid matching the preflight's own literal;
the failed unanchored probe is retained. All native and production gates remain.

Research informs the intended attack, not proof of a successful animation:
the [SRNL wild-pig biology report](https://www.wildpiginfo.msstate.edu/pdfs/SRNL-Mayer-Biology%20Damage%20Control.pdf)
describes shoulder/flank-oriented tusk strikes and charges in adult pig contests
(printed page82). Adapting the supplied run and head-lift poses into a brief
game attack is a project inference; no published source motion was imported.

Next review order: boar attack, fawn proportions/deaths, consistent darker bear,
then adult clips still marked PROPOSED. After author verdicts, solve the remaining
native routing/export gates with an exact state table instead of guessing slots.
