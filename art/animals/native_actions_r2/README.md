# Complete supplied animal actions â€” R2 review

Author2026-10-09: start each animal and work through the checklist; no corpse
removal, no unsupported wolf juveniles; use as many pre-made animations as possible.
This round prepares complete **human-authored bear/boar action clips**. Approved
wolf R16, deer/stag R4 and bear/boar R1 rest scenes are preserved. L-28 and
L-28-ANIM remain OPEN; no sprites, runtime change, installation or game/desktop use.

## Source and candidate distinctions

- Bear: WildMesh3D original35-bone FBX,81 native30fps actions. Exact original
  standing/look-around, walk/run, eating, attacks, death and sitting clips are
  copied, with measured root-only floor fitting. Geometry/skin/UV/rest bones and
  all original action curves stay exact; original material maps stay packed.
- Boar: AnimalMesh3D original72-bone FBX,11 native60fps clips. Observe/alert,
  walk/run, sniffing, feeding and `wound` are copied. Review samples every second
  source frame at30fps, preserving action duration. **`wound` is a standing hit
  reaction, not an attack or a death.** Boar attack remains missing.
- Quaternius farm Pig: exact **CC0** archive, native blend and FBX in
  [PIG_INTAKE.json](PIG_INTAKE.json), credited/registered before importing. The
  **FBX only has Idle/Jump; original Blender has Death/Idle/Jump/Run/Walk/WalkSlow.**
  Inspect actual native files instead of concluding a pack lacks an animation
  from its FBX alone. Incidental unverified image references in the native blend
  are not recovered/rendered/copied into the boar scene. Original evaluated Death is a potential full-body
  boar donor; a separate probe never replaces the approved model/rests.

Boar page terms allow personal use, conflicting with CC-BY metadata. Local
personal previews are authorized; public sprites/redistribution remain BLOCKED
in the main release ledger. Bear and Pig have separate verified licences. Exact
inputs, frozen recipe hashes, sources, native/action frame counts, outputs,
failure evidence and completed replay results belong in REVIEW_RECEIPT.json.

## Review procedure and reproduction

1. Run the main animation workbench `doctor`, unit `routes` and local `sources`.
   There is no implemented bear/boar animal route. Use actual animal inventories,
   not the humanoid donor registry. Read the current approved rest receipt.
2. Register every new source/recipe with exact hashes before execution. Keep LF
   recipe bytes so Windows Git checkout does not change a frozen recipe hash.
3. `animal_native_actions_r2_prepare.py -- --animal bear` (or boar) copies the
   whole native action and measures quarter-source-frame root contact. Never
   author disconnected single-limb motion when a complete source exists.
4. Use R5 renderer for new native batches: `--animal bear --clips ... --batch ...`.
   It measures full-clip bounds, uses original maps/R1 review light and30-degree
   elevation, displays two angles and retains every requested source frame.
   Ordinary gait review follows horizontal source pelvis travel; attacks stay
   fixed within their complete measured envelope. Preview zoom is not game scale.
5. R6 reopened audit checks the exact scene, all displayed frame/view projections,
   visible floor and all protected geometry/native-action hashes. It preserves
   the old source12cm-bound failures rather than treating root fitting as a waiver.
6. Package full clips and five-phase two-view sheets with
   `animal_native_actions_r3_package.py --prepare <preparation receipt>`. The generated review manifests record
   every input frame hash and decoded GIF duration/frame count. Walk/run repeat
   several original cycles for viewing. Death adds a labelled one-second final
   **presentation hold**, never disappearance or new source keys.
7. Inspect the complete multi-angle actions. Record actual author approval,
   then do eight-facings export only after exact native state/frame/alternate/age/
   shadow mapping is proven. No pre-made clip count substitutes for that audit.

Scripts never overwrite an existing frozen scene/render bank/review folder.
[Framing failure review](FAILURE_REVIEW.md) preserves the original stopped banks
and the real-production camera RED/GREEN witness. Review files are private in
Downloads/Byzantine Animal Actions R2; the checked-in receipt records relative
storage categories/hashes, without distributing third-party binaries.

## Next uncovered checklist entries

Actual boar attack/death suitability; deer/stag arrow-death attachment and fawn
states; wolf upright-sitting coverage; exact lion/bear and boar carrier decisions;
complete native eight-facings/state/alternate/shadow routing and author live QA.
Source availability and offline approval remain separate from game completion.

## Completed round evidence

All19 native actions and the donor death candidate have complete reviews:5192 native and68 donor raw render frames, each hashed and alpha-crop checked;5260 freshly reopened frame/view geometry/floor/projection samples pass. Original87 bear/17 boar saved action signatures and approved five rest-scene hashes remain exact. Offline preview pass is not all-fraction/native/anatomical/author acceptance. See REVIEW_RECEIPT.json for every source and result.

R3 boar donor explicitly preserves72 original rotation modes. They were already all quaternion, so R2 and R3 saved prototype scenes are byte-identical; this adds a guard, it does not establish a prior defect. R7 includes terminal frame66 when half-rate sampling would stop at65. Existing supplied boar clip endings are odd and were fully covered. Presentation remains30fps; the extra terminal half-step is held for one review frame, with a labelled one-second corpse hold. No other original clip is changed.
