# Animal sprite pipeline for AI and human maintainers

Use this document when correcting/importing animals. Do not restart from a
review-gallery screenshot or assume an exporter inherited the troop pipeline.
The R4 incident is `docs/engineering/L28_ANIMALS_021_VISUAL_FAILURE_REVIEW.md`.
The root rule is the shared FAILED_CHANGE_REVIEW/ENGINEERING_REVIEW policy.

## 1. Freeze source and installed state

Read art/animals/ANIMATION_CHECKLIST.md, approved source receipts and current
animal release. Freeze game DLL/version/config/log/frames.tsv/export hashes
before changes. Log collection time and before/copy/after equality. Keep failed
sources/receipts immutable. Claim only your paths and backlog rows; no shared
dirty runtime rebuild or desktop/game launch.

Verify each source/licence/credit in docs/assets/landscape_assets.json,
CREDITS.md and the release PROVENANCE.json. Run check_asset_provenance before
opening Blender files. Derived approved scenes must match their recorded hashes.
Private/restricted inputs remain private; native extracted references stay local.
No borrowed lookalike licence, public upload or automatic licence reassignment.
R4 preserves exact plan/native metadata bytes in art/animals/visual_r4. Restore
source_plan.json to work/animal_export_r2/plan.json and native_metadata.json to
work/animal_export_r2/native/native.json in a separate render checkout. Restore
scene files from existing R2 approved-source ledger; each must match its recorded
SHA-256. Missing sources fail closed; do not silently substitute another scene.

## 2. Measure native contracts before rendering

Extract the carrier's own native first8 frames and complete sprite metadata from
the pinned resources.assets, including64PPU, pivots, original dimensions and
alternate/chop states. Record exact byte hash and animal group/material IDs.
Build explicit native state/phase/facing/age/alt mappings; do not guess frame
indices or infer native animation timing from a preview GIF.

Native direction order:0 back-right,1 right,2 front-right,3 front,4 front-left,
5 left,6 back-left,7 back. For a model facing-Y, the established troop method is
a fixed-Y orthographic camera30° above ground and a whole-model turntable angle
`(3-facing)*45°`. If moving the camera instead, its equivalent azimuth is
`225+facing*45°`, never the failed minus expression. A different donor axis must
be measured and normalized once on a render-copy parent, not guessed per clip.

Verify all8 silhouettes against native references and signed forward projection
before baking actions. Correct Walk alone is insufficient: the same contract
must cover attacks/rest/deaths/corpses, variants, fawns and alternate sprites.

## 3. Reuse the troop render process deliberately

R4 `art/animals/visual_r4/inputs.json` pins exact source/helper hashes. Current
implementation reuses the actual production setup/render/camera and finishing
functions from main art/hoplite/sprites. This avoids a separately drifting copy.
Clone the companion and main repos side by side. Exact executed helper bytes
are archived in art/animals/visual_r4/troop_helpers (including CRLF when present).
The renderer still executes only hash-checked sibling paths: if their hashes
differ, stop, then use a separate render checkout with these frozen files copied
to the input paths. Do not overwrite another agent's live sibling checkout.
Never silently accept a changed hash or normalize byte-pinned inputs.
The same source bytes are recoverable from the frozen companion commit.

- Fixed30° camera, native-size canvas, same integer ground pivot in every pose.
- One per-species world pixel density across every state. Enlarge canvas if
  needed; never shrink/recenter by pose. R4 retains R2 calibrated native px/m,
  with a corrected64PPU import. A calibration change requires equal-scale review.
- Cycles64 samples, filter.75, Standard/sRGB, no denoise/adaptive/random frame
  seed. Thread count2; headless OptiX. No interactive window/desktop control.
- Camera-relative area key/fill and world from the approved named troop preset.
  Rotate the whole actor, keep camera/lights fixed. Tune new species via native
  comparisons; do not call a single approved model's light parameters universal.
- Source models/rigs/actions/skin/UVs remain unchanged. No animation repairs are
  hidden inside export. Blood/arrow visibility follows the existing death clip.
- Ground shadow comes from actual evaluated posed-mesh triangles, projected to
  ground with the documented troop shear, union-rasterized3x then reduced, black
  alpha149. Do not flatten a side-view body bitmap into a guessed shadow.
- Use native-size beauty pixels. Apply alpha-preserving interior sharpening at
  final size, not an outline or broad alpha-edge sharpening. R4 uses the existing
  finish_body amount.8/saturation1.1 with protected alpha; further tuning is a
  named reviewed candidate. Pixel texture definition needs a real-size review.

## 4. Render, finish, map and validate

Use absolute input/output paths. Blender can save relative paths against a drive
root, and default script errors can still return0. Always pass
`--python-exit-code 17` and require the final source-bound manifest plus expected
frame counts/hashes. Do not resume into stale outputs with new settings.

```text
blender --background --factory-startup --python-exit-code 17 -t 2
  --python tools/animal_visual_r4_render.py -- --inputs <absolute inputs.json>
  --out <absolute fresh output> [--full]
python tools/animal_visual_r4_check.py --baseline
python tools/animal_visual_r4_check.py --baseline --ppu-only
python tools/animal_visual_r4_check.py --out <candidate-regression.json>
python tools/animal_visual_r4_review.py --raw <render output> --out <review folder>
python tools/animal_visual_r4_pack.py --work <full review folder> --out <fresh bank>
```

Baseline tests must fail with the specific named old defects; candidate14 checks
must pass. The test reads actual exporter/constructor source. It does not execute
the real native draw path. Check all alpha bounds, ground pivots, source hashes,
shadow exclusion and decoded full loops before claiming a proposal is ready.
Review native1x and labelled enlargements; normalize PPU for side-by-side size.
Do not compare a native close-up against a smaller custom sprite as equal scale.

Native metadata must match native_metadata_receipt.json before packing.
Full review keys include species, action, phase-count, facing and phase: never
index multiple actions by species/facing alone. Only107 comparison/side-Walk frames are cached in RAM; full Walk coverage is
not cached. Other actions are read from distinct finished PNGs. The finisher
saves an atomic finish_progress.json every100 frames; --resume rejects changed
raw manifest/input/finisher identity and rehashes every completed PNG before
reuse. A partial directory without its exact checkpoint is reprocessed from raw.

Full bank requires every chart-derived key, all8 facings, every active variant/
age/alt. Pack final pixels/pivots exactly; verify image bounds, no clipping and
exact reconstructed packed pixels. Preserve native cadence and save identity.
AnimalArt imports at64PPU with Point filtering; read back actual constructor
metadata and atlas bytes. Animals without team regions use RGB; do not invent a
team mask. Any new shader/cutaway requirement is a separate audited change.

## 5. Review and deployment

Human preview review precedes another game installation under the author's
standing process. Keep proposals and installed/accepted states distinct. All
runtime changes require warnings-as-errors, retained startup lifecycle/kernel/
binding gates, official dependency check, committed-source build and shared
closed-game guarded transaction with backup/rollback and protected-file hashes.
Never install from dirty canonical code or launch the game for the author.

After the author tests, collect bounded driver/place/draw/state logs yourself.
Verify native-facing movement, attacks, rest, deaths, mixed palettes, saved map,
offspring/hunting and untouched desert behavior. A passed bake/ABI/log READY is
not visual or behavior acceptance. Never close L-28 before live author verdict.

## 6. Publish and test the review app

After full finishing, run animal_visual_r4_app.py --review <complete folder>
--host <existing Animal Review App>. It rehashes all4504 frames, verifies46
actions with8 complete facings, backs up both indexes, and adds a corrected
sprite view while preserving208 old files. Source3D and corrected2D notes
use distinct storage; neither closes an official issue or installs assets.

Run animal_visual_r4_app_check.cjs through bundled Node/Playwright with an
isolated headless browser. A local headless-shell dependency can be placed in
work/animal_visual_r4/browser-runtime using PLAYWRIGHT_BROWSERS_PATH and
playwright install chromium --only-shell; never control a user browser. The
check selects368 loops, loads704 distinct first/last frames, steps/plays/pauses,
compares size/zoom, writes notes in its isolated profile and switches3D/2D.
File-origin canvas pixels are tainted; do not claim browser RGBA readback. Use
the offline alpha/crop/atlas gates for pixel integrity and inspect the saved
headless screenshot. This remains preview verification, not native gameplay.
