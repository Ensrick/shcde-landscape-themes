# L-28 animal facing and definition failure — 2026-10-11

Author: “All the animals walk sideways, and they look very indistinct, lacking
sharpening and definition. Did you use the process we've been using to make
Byzantine troops?” Clarification: “All actions appear to be done sideways”.
Status: FAILED visible review of0.2.1. Original approved motion/models remain
approved; this installation's facing/appearance is rejected. L-28 remains open.

Astra owns this investigation. No game launch/desktop or unrelated modifications.

## Preserved evidence

0.2.1 source3e6bda2dec9bc8f366782cdd81500413f7de3641, installed DLL
3dd767d12a339ab81b85ab10e2b1719e880b47447f4c5f2516588666a1b58d87.
Historical receipt main runtime/abi/receipts/20261011-135350.json unchanged.
Local snapshot work/animal_visual_failure_r4/20261011-230629Z contains original
log/config/DLL/table/export and before/copy/after hashes plus UTC collection time.
Log ends application quit18:04:31CDT. It now proves native callback, actual shell
destruction, persistent driver tick, runtime construction, Greek placement and
draw callbacks. Startup correction is observed working, not an appearance pass.

Extracted native/import metadata and failed eight-direction comparison are in
the same snapshot. Native body_deer/hyena/lion/pikeman/archer first frames all
have64PPU. The images preserve original pixels; the audit sheet is labelled2x.

## Findings and complete path audit

P1, reproduced: tools/animal_export_r2_render.py uses camera azimuth
`225-facing*45`. With the source facing-Y, native front slot3 gets a left side
view. Native expected direction order is0 back-right,1 right,2 front-right,
3 front,4 front-left,5 left,6 back-left,7 back. R2's order reverses handedness.
The troop method uses fixed camera-Y and turntable `(3-facing)*45`; equivalent
camera rotation is `225+facing*45`. Fix every bank/action/variant/alt, not Walk.
Verification: actual production azimuth expression versus independently checked
native sheet and signed projected source-forward vector, all8 facings.

P1, reproduced: AnimalArt.Sprite.Create uses100PPU instead of the extracted
native64PPU. Native-calibrated pixels are therefore displayed at64% intended
world size. Texture filtering is already Point, so import scale is a distinct
defect. Fix to64 without resizing models per pose. Test actual constructor call.

P2, observed process deviation: animal export uses4 Cycles samples, default
filter width, broad world fill, rotating camera and a512->256 Lanczos reduction.
The approved troop renderer uses64 samples, filter.75, fixed camera/turntable,
explicit camera-relative area key/fill and native-size final pixels. The small
UnsharpMask at packing is not an equivalent finishing pipeline. Use the existing
troop setup helpers with frozen source hashes, model-specific fixed world scale,
same30degree elevation and source poses. Render native-size pilot first; reuse
the established alpha-preserving interior sharpening for requested definition.
No halo/outline or sharpness claim may replace actual-size visual review.

Production path audited: approved source/action -> exporter camera and scale ->
native phases/facings -> finish/shadow -> pack exact keys/pivots -> frame table ->
Art.Get -> Sprite.Create/texture filtering -> native-first draw assignment.
This correction needs no placement/save/AI/native-hook or animation changes.
Identity and native cadence remain unchanged. Pixel bounds, alpha/pivot/atlas
integrity and equal game-relative scale must be checked before a new install.

## Acceptance and remaining work

| Case | Required result |
|---|---|
| Every action,8 directions, every variant/alt | Correct handedness and facing; complete native keys |
| Sprite import | Native64PPU, Point filtering, stable ground pivot |
| Definition | Native-size sharp model/texture detail, stable lighting; author visual approval |
| Model/action source | Exact approved scene hashes and unchanged source animation |
| Existing runtime | Retain0.2.1 process ownership; placement/save/balance/AI unchanged |
| Deployment | Committed-source, closed-game lock/backup/whole ABI/asset verification |

Actual-source old facing and PPU probes fail separately with the named defects;
R4 candidate14 source checks pass. Independent pilot/all-direction source review
passes107 images. Full raw export4504frames/46jobs completed in all8 directions;
original8 scene hashes are unchanged. Native metadata is hash-pinned before
packing; the full packer independently decodes every finished atlas crop/pivot.
R4 lifecycle21/kernel34/installed bindings43 pass offline. Native playback,
cadence and author appearance acceptance remain unverified.

Full finish A failed after3200 frames because NumPy could not allocate1.5MiB.
The process exited1; no complete manifest, packing or installation was declared.
Preserved work/animal_visual_r4/failed_finish_a.log. Windows memory snapshot after
exit showed4.5GB physical/18GB virtual free; other background jobs were not closed.
Reduced the Walk preview cache576->107 frames and added atomic source/hash-bound
checkpoints every100. Exact107 pilot PNGs remain byte-identical; actual production
resume succeeds and mismatched finisher checkpoint fails before image reuse.
B reprocesses from raw, without trusting unreceipted partial A images. An interrupted
B can use --resume only when raw manifest, inputs, finisher and finished PNG hashes
match. B finishing/packing and committed staging are still pending at this checkpoint.

The author requested preview review before another installation. Preparing the
full offline bank does not authorize another install without that review. Preserve
failed R2/R3 outputs and issue OPEN status; retain installed0.2.1 until review.

## 2026-10-12 completed offline correction, not installed

B was interrupted at1100 while the task continued across turns; exact checkpoint
resume C completed4504/4504. Original8 approved source scene hashes unchanged.
Finished all46 action banks/368 direction loops with alpha/bounds checks; exact
7792 native keys in11 atlas pages pass decoded RGBA/dimension/pivot roundtrip.
Full finished manifest30695e4b1afff718585107268c7c1f550c2d1aaab7bf03f9de68f3f26c84cb3c.
Existing Animal Review App now opens Corrected game sprites; all208 old files
and notes namespace preserved,3D sources still accessible. Native64PPU means
1.5625 times the installed100PPU linear size; no per-pose/model resizing.

Headless isolated UI: all368 facing/action selections and704 first/last images
load and draw; playback,step,scale/zoom,notes and old3D mode pass,zero page
errors. Canvas file-origin readback is intentionally unavailable; all pixel/alpha
integrity is checked offline. Initial browser probe had no installed browser,
then a file-origin canvas-readback probe was refused; neither was called a pass.
A private local headless-shell test dependency was used; no user browser/desktop
or game controlled. Warnings-as-errors R4 build passes0warnings/0errors.

Art/animals/visual_r4/{verification,browser_checks,app_update_receipt,resume_checks}.json
records the achieved boundaries. LandscapeAnimals0.2.1 remains installed and
rejected for appearance; R4/0.2.2 is RENDERED/PROPOSED only. No guarded install,
native playback verification, author preview approval or final acceptance yet.
L-28 and main C-LAND-03 remain OPEN; boar native behavior remains withheld.
