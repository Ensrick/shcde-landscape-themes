# Bear and boar native rest review â€” 2026-10-09

Following author approval of deer/stag rest, show bear/boar lie-down, rest and
get-up using their own native human-authored clips. PROPOSED local review only;
no sprite export, runtime change or installation. Parent L-28 remains open.

## Sources and actual motion

Bear: WildMesh3D, Realistic Animated Bear 3D Model, CC BY4.0.
https://sketchfab.com/3d-models/bffc3c87d2d148ff8533e1cc8a11c9f1
Original FBX/five maps are registered in assets_src/bear_wildmesh_r1.81 actual
actions at30fps. Review: Trans_Stand_to_Lying f1â€“92, Lying_Breathing_01 f1â€“127,
Trans_Lying_to_Stand f1â€“121. Author warns of known rig problems. Walk/run/trot,
sprint/sitting/attacks/standing death exist; not yet accepted game coverage.

Boar: AnimalMesh3D, Animated Realistic Boar â€“ 3D Animal Model.
https://sketchfab.com/3d-models/f672a7fd93e84997b80a54ba30956111
BOAR_PERSONAL_INTAKE.json preserves exact source hashes/primary evidence. Page
permits personal use only; CC BY4.0 metadata conflicts. Local personal review
ONLY, no public asset sharing/shipped sprites. Main release ledger BLOCKED.
Original Boar.fbx/Boar.png/Boar_Hair.png: assets_src/boar_personal_review_r1.
11 actions at60fps: alerted, digging feeding, laydown, observing, run, sleeping,
sniffing, trot, wake up, walk, wound. Review: laydown/sleeping f1â€“201, wake up
f1â€“197. No explicitly named attack/death; wound needs inspection, not automatic
substitution. Arrow death/juvenile/native combat coverage remains open.

## Reproduce headlessly

Use Blender5.2 --background --disable-autoexec --python-exit-code 1 -t 2.
Freeze scripts as LF, register exact SHA/bytes BEFORE use. Never edit used
recipes. VERIFIED provenance means source identity/intended-use evidence, not
animation acceptance, visual success, release clearance or passed geometry.

1. tools/bear_boar_inspect_r1.py inventories actual sources/actions/native fps.
2. tools/bear_boar_prepare_r1.py packs original maps, preserves mesh/UV/weights,
   rest bones and all original curves. Three exact native action copies plus
   quarter-frame CONTACT_ROOT Z fit; no joint/skin/pose changes.
3. tools/bear_boar_audit_r2.py reopens candidates, checks original signatures
   and quarter-frame contact. Original12cm source-bound FAIL remains recorded.
4. tools/bear_boar_render_r4.py --animal bear or boar [--pilot] uses native maps,
   30-degree orthographic camera, Eevee384, sun2.5/broad600W area fill; floor
   hidden only in review. Five phases/four angles per pilot; full two opposite
   angles45/225. Boar60fps is sampled every2 native frames for display30fps;
   all original60fps keys remain. This sampling is not a sprite export.
5. tools/bear_boar_cycle_joins_r1.py measures endpoint joins across every visible
   mesh, including Rise-to-LieDown wrap; no silent smoothing/threshold waiver.
6. tools/bear_boar_preview_r1.py assembles complete down/rest/rise GIFs/phase
   boards using original PNGs on a neutral backdrop.30/30/40ms cadence,
   decoded frame/duration checks, exact input hashes and byte-identical private
   native backups. Actual counts/hashes in REVIEW_RECEIPT.json.

Namespaced R/pilot/full outputs must not overwrite failed evidence. Raw assets
remain ignored; private reviews: Downloads/Byzantine Animal Review R3. Git
contains recipes, hashes and documentation, not models/maps/rendered sprites.

## Retained failures and limits

R1 render failed invalid Cycles persistent-data property and premature boar
dispatch. R2 fixes ordering/property; pilots completed, boar fur grain poor.
Material inspection found untextured NormalMap nodes with strength0: no evidence
of missing supplied normal maps, so no speculative material repair. Maps kept.
R3 Cycles32 denoised renders deliberately interrupted for cost under concurrent
renders. R4 distinct Eevee review is not claimed Cycles/final-game pixel identity.
Audit R1 deliberately interrupted as slow redundant per-vertex object evaluation;
R2 caches per object/sample with identical thresholds and checks.

Original geometry/all81 bear and11 boar curves protected. Both sources exceed
the exploratory12cm below-Z0 surface/contact bound: FAIL retained, not waived.
Corrected visible-floor checks are separate; no proof of perfect skin, paw
support or absence of sliding. Bear native nonuniform object scale retained.
All-mesh rest-to-rise max error ~2.2mm bear/~21.7mm boar; wrap ~2.4mm/~26mm.
These native source joins require author review; root contact bound remains open.
Clips are not silently blended/stretched/replaced. Exact results and private
backup hashes in REVIEW_RECEIPT.json. Author approval/live-game QA pending.
