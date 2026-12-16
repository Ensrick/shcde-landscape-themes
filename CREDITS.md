# Credits and provenance

> **Licence decided 2026-12-16:** original project art and code, including AI-assisted art, are MIT (see `LICENSE`). Where an entry below says the public licence is "undecided", read MIT. Third-party entries keep the licence listed for them.

Third-party materials used by the landscape themes. A material is used only after its licence is
verified and recorded here (../shcde-byzantine-mod/CONVENTIONS.md section 5). Rows marked TO FILL
need the author's source pages; until then the material stays local.

| Texture or model | Author | Page | Licence | What we use it for | SHA-256 of the download | Status |
|---|---|---|---|---|---|---|
| Grass Medium 01 | Rico Cilliers; Rob Tuytel | https://polyhaven.com/a/grass_medium_01 | CC0 1.0; https://polyhaven.com/license | sparse ground tuft prototype | 58943C416437DB58413530E7E07F81576BD6BECE1EFB8A897C34A6A5D0D9F3D6 (local blend) | VERIFIED official asset page 2026-10-04; ignored assets_src/grass_medium_01_4k/ |
| Grass Medium 02 | Rico Cilliers | https://polyhaven.com/a/grass_medium_02 | CC0 1.0; https://polyhaven.com/license | sparse ground tuft prototype | D7B57FC7D77D963D84968D65E1A0F3EDEB921B864C94893DCD71154250C22763 (local blend) | VERIFIED official asset page 2026-10-04; ignored assets_src/grass_medium_02_4k/ |
| Withered Grass | Charlotte Baglioni | https://polyhaven.com/a/withered_grass | CC0 1.0; https://polyhaven.com/license | custom Earth base material | 8D437775931F5BBBBB29AB270142AA9138CFEBBC1C5206F9B8F69D21B69D3C2E (local blend) | VERIFIED official asset page 2026-10-04; ignored assets_src/withered_grass_4k/ |
| Leafy Grass | Charlotte Baglioni | https://polyhaven.com/a/leafy_grass | CC0 1.0; https://polyhaven.com/license | low groundcover material patches on flat Earth | C34ED05706CC3233162A267B3784F4459FDFE2C3C10069E756422B92FE81055C (local blend); texture hashes in R3 recipe | VERIFIED official asset page 2026-10-04; ignored assets_src/leafy_grass_4k/ |
| Custom 3D ground textures (DESIGN.md lines 72-73) | TO FILL | TO FILL | TO FILL | ground renders | TO FILL | UNVERIFIED, local only |
| Tree models (purchased; the only copies are in Downloads) | TO FILL (see art/trees/README.md) | TO FILL | purchased licence, clause on redistributing renders TO FILL | tree sprites | TO FILL | UNVERIFIED, local only; copy the purchase files out of Downloads into an ignored assets_src/ folder |
| Native and SH1 DE frames recoloured (DESIGN.md) | Firefly | n/a | Firefly's own; not redistributable | installed locally for comparison | n/a | never ships (DESIGN.md Firefly rule) |
| Dirt | Charlotte Baglioni | https://polyhaven.com/a/dirt | CC0 1.0; https://polyhaven.com/license | new bare Earth baseline, no grass; sun-soaked lighting preview | 03B7A5DA241198472007693F7FB10BD94C8CEB97214C829A6F2B6CCF3AB1B618 (author's dirt_4k.blend.zip) | VERIFIED official asset page and licence 2026-10-05; ignored assets_src/dirt_4k/; preview only |
| Grass Path 2 | Rob Tuytel | https://polyhaven.com/a/grass_path_2 | CC0 1.0; https://polyhaven.com/license | retained earlier ground reference, not imported by R13 | all source hashes in docs/assets/landscape_assets.json | VERIFIED official product page and licence 2026-10-06 |
| Legacy stone_small_abc | unknown | CGTrader file ID 3821243; exact product unresolved | UNVERIFIED | retained reference only; excluded from new renders | blend, maps and matching archive hashes in docs/assets/landscape_assets.json | Sep27 download recovered; origin alone does not prove creator/licence. User authorized original replacements |
| Original Mediterranean limestone | Astra (ChatGPT Codex), for this project | tools/create_mediterranean_stones.py | original project work; public art release licence undecided | five procedural stone shapes and material, sparse grass overlay | generator hash in docs/assets/landscape_assets.json; recipe/placements in R13 manifest | VERIFIED original authoring 2026-10-06; no downloaded stone input |

Ground source-file inventory and mandatory preflight: docs/ASSET_PROVENANCE.md.
Existing generic TO FILL entries remain unresolved; this ground audit does not
certify unrelated tree/legacy outputs or change installed files.

Original R14 embedded limestone: tools/create_mediterranean_stones_r14.py,
derived from the original R13 authoring source. Astra (ChatGPT Codex),
2026-10-06; no downloaded input. New generator hash in the source inventory.

Original R15 mixed-size additions: tools/create_mediterranean_stones_r15.py;
uses the original R14 meshes/material with an append-only scatter. Astra
(ChatGPT Codex),2026-10-06. Both generator hashes registered before rendering.

## Original rocky-field limestone R1 (2026-10-06)

Astra (ChatGPT Codex), original project work: `tools/create_mediterranean_stones_rocky_r1.py` adds 800 deterministic placements to the unchanged R15/R14 original meshes and matte procedural limestone material. No imported stone asset. Widths 0.045–0.48 m, buried bases and category-specific exposed height caps; the soil remains flat. Source hash and dependencies are registered in `docs/assets/landscape_assets.json`. Public licensing of original project art remains undecided.

## Original terrain surface and limestone R2 (2026-10-06)

Astra (ChatGPT Codex), original project work: `tools/create_mediterranean_stones_rocky_r2.py`
creates 48 limestone shapes and deterministic irregular placements;
`tools/mediterranean_surface_detail_r2.py` authors independently phased mineral
noise/bump/roughness and blade colour grain over verified Poly Haven grass PBR
maps. Source maps, UVs, alpha and normals retained; no downloaded stone inputs.
Exact source hashes and recipes are registered in docs/assets/landscape_assets.json.
Public original-art licence remains undecided. Prior rounds stay unchanged.


## Terrain R4 scale review (2026-10-07)

`tools/render_mediterranean_rocky_r3.py` is an original project recipe by Astra
(ChatGPT Codex). It reuses the registered R2 limestone/surface helpers and CC0
Poly Haven Dirt and Grass Medium01/02 sources, with a1.25 geometry scale and
recalibrated2/5/25/55/80% projected grass coverage. No new downloaded input.
Inherited textures, roughness, normals and surface grain remain. Original
recipe hash is registered in docs/assets/landscape_assets.json. Public art
licensing remains an owner decision. Firefly rock/marsh previews remain local,
ignored derivatives, not CC0 assets or distributable art.


R6 terrain source recipe: `tools/render_terrain_shadow_r6.py`, original project
work by Astra (ChatGPT Codex),2026-10-07. Reuses the registered R3/R2 limestone
and verified Poly Haven CC0 grass/dirt models/maps; no new download. Sparse
Earth stone subset, fewer Rocky stones and a taller/narrower grass probe.
Recipe hash registered before use; public original-art licence remains undecided.
`tools/preview_terrain_shadow_r6.py` is the companion original finishing/review
recipe by the same author: source-derived coverage, milder grass enhancement
and shade-preserving soil grade. No new texture source or manually painted mask.


## AI-assisted terrain source textures R7 (2026-10-07)

Author-directed built-in `image_gen` outputs, prepared by Astra (ChatGPT Codex):
`assets_src/terrain_texture_r7/soil_ai_raw.png` edits the verified Poly Haven
Dirt diffuse reference (CC0); `limestone_ai_raw.png` is a new generated unlit
mineral texture with no external image reference. Exact prompts, raw outputs,
input/output hashes and mean-centred periodic preparation are preserved in the
round source folder and registered before rendering. The source maps feed the
3D material via `terrain_texture_material_r7.py`; no final terrain render was
generated or edited by AI. Original PBR grain/normals and procedural limestone
geometry remain in use with their existing credits. No public licence is
inferred for AI-assisted project art; the owner decides the release licence.


## Greek-country terrain textures R8 (2026-10-07)

Author-directed built-in `image_gen` edits of the project's R7 raw soil and
limestone maps, prepared by Astra (ChatGPT Codex). Raw output files, exact prompts,
edit-target SHA-256, neutral-centred periodic maps and authoring scripts are in
`assets_src/terrain_texture_r8/` and the asset registry. No final terrain render
is AI-edited. Original Poly Haven CC0 maps and original limestone meshes remain
credited separately. Public release licence of original/AI-assisted art remains
undecided; it is not automatically CC0.

Palette reference, viewed only: [Rural landscape in the Argolid countryside](https://commons.wikimedia.org/wiki/File:Rural_landscape_in_the_Argolid_countryside_(50451481806).jpg),
Julien Seguinot, [CC BY-SA2.0](https://creativecommons.org/licenses/by-sa/2.0/),
verified2026-10-07. Sunny limestone/ochre/rust-brown colours inform a verbal prompt;
no photograph pixels are redistributed in the assets, sampled into a map, or
submitted to image_gen. The photo is retained only in the ignored authoring cache;
its hash is in prompts.json. Also evaluated then rejected as unsuitable for sunny
colour study: [1.The olive grove.jpg](https://commons.wikimedia.org/wiki/File:1.The_olive_grove.jpg),
Freideriki Dionysopoulou, CC BY-SA3.0, verified2026-10-07. It is not used by R8.

`tools/append_terrain_stones_r8.py` is original project work, deterministic new
buried fragments on Thin and Thick grass. It reuses registered original R2 stone
shapes and material, preserves the previous stone prefix, and lets real grass
geometry obscure added stones. No unverified downloaded stone asset is used.


## Animated Oak Trees source - Kermes oak R1, 2026-10-07

[Animated Oak Trees](https://sketchfab.com/3d-models/animated-oak-trees-fcb0374d91334eb7a119bfc316167f7e)
by [Jagobo](https://sketchfab.com/Jagobo), [CC BY4.0](https://creativecommons.org/licenses/by/4.0/).
Verified from the primary Sketchfab model API2026-10-07. Attribution and a
modification notice are required if used; do not call this CC0. Download archive
and all six source-file hashes are in docs/assets/animated_oak_intake_2026-10-07.json.
Current status: PROPOSED Kermes-oak R1, imported after registering all6 verified
source files. Complete lifecycle review candidate; not approved FINAL or installed.
Changes: compact crown, evergreen-inspired leaf material, sampled original wind,
four growth stages, rooted cuts, ground-contact felling and progressive harvest.
Generic donor oak leaf silhouettes remain. Attribution/change notice travels
with candidate renders. Original project cutting helper frozen in
tools/kermes_oak_mesh.py; standing topology preserved, only cut copies weld seams.
No downloaded source model/texture archive is committed here.


## Authored oak wind R4 (2026-10-08)

Standing wind authored by Astra (ChatGPT Codex) using the project forest
continuous root-pinned displacement field. Recipes and hashes are registered
before use. Jagobo Animated Oak Trees geometry and textures remain CC BY4.0,
with the original attribution above. Only standing motion is replaced; approved
R3 fall retains its historical source-derived branch rebound. Original project
recipe public licence remains undecided. No new external source.


Oak gust timing review R1 (2026-10-08): original delay-only helper by Astra
(ChatGPT Codex), using the credited R4 render. Jagobo CC BY4.0 attribution
is retained. No source geometry, texture, motion pose or decoded pixel edits;
only review GIF delay fields. Original project recipe licence undecided.


Young oak development R5 (2026-10-08): original branch-subtree/whole-leaf-card
selection recipe by Astra (ChatGPT Codex). Jagobo Animated Oak Trees source
geometry, skeleton and textures retain CC BY4.0 attribution above. No new
external source, AI texture or source animation is introduced. No extra scale
change. Original project recipe public licence remains undecided.

The R5 mature-isolation verification recipe `tools/check_young_oak_mature_r5.py`
is original project tooling, also registered before execution. It introduces no
new art source or third-party licence. Jagobo attribution above remains required.

Young oak posture R6: original smooth stem correction, source landmark capture
and review helpers by Astra (ChatGPT Codex); source geometry/textures/rig from
Jagobo Animated Oak Trees, CC BY4.0 as credited above. No new external art.
Recipe public licence remains undecided. Registered before scene use.
## Olive leaf-only brightness review R1 and animal audit (2026-10-08)

Native olive atlas, foliage mask and animal sprites: Firefly Studios,
locally installed Stronghold Crusader Definitive Edition / Stronghold
Definitive Edition assets. Proprietary native pixels remain in ignored local
review caches, never this commit. No public redistribution permission is inferred.
The existing installed olive treatment is refined using its native foliage
mask; no third-party art is imported. `preview_olive_leaf_lift_r1.py` is an
original deterministic project recipe by Astra (ChatGPT Codex), public art/recipe
licensing undecided. Source hashes and exact checks accompany the local preview.
## Quaternius deer, stag and wolf intake R1 (2026-10-08)

Quaternius, Ultimate Animated Animal Pack, [primary source](https://quaternius.com/packs/ultimateanimatedanimals.html), [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/), verified2026-10-08. Local archive Animated Animal Pack-zip.zip contains Deer.fbx, Stag.fbx and Wolf.fbx with embedded materials and animation. Original author meshes/rigs/clips preserved for review; no Stronghold1DE animal art. Exact archive/source hashes and intended use recorded in docs/assets/animals_quaternius_intake_r1.json before Blender import. Pig/boar and other animals remain later scope. Original intake and review helpers by Astra (ChatGPT Codex); original project recipe public licence undecided.
## Realistic wolf demo fit R1 (2026-10-08)

"WOLF - Realistic 3D Model (DEMO FREE)" by WildMesh 3D, [original](https://sketchfab.com/3d-models/wolf-realistic-3d-model-demo-free-8840b859a566485c874a27b1731e1db8),
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Changes in this local proposal: fit/adapt Quaternius CC0 wolf motion; original
model, texture and rig preserved. Requires attribution; noncommercial use only.
Exact archive identity/licence/file hashes: art/animals/wolf_demo_fit_r1/source_receipt.json.
No public redistribution or installed game changes in this review round.
## DEER - Realistic 3D Model (DEMO FREE) intake (2026-10-08)

DEER - Realistic 3D Model (DEMO FREE) by WildMesh 3D, [original](https://sketchfab.com/3d-models/3997d669818c4e0d8c8bcafb0a1ae2ee),
[CC-BY-NC-4.0](http://creativecommons.org/licenses/by-nc/4.0/).
Preserved model, maps and source rig; local fitting will adapt Quaternius motion.
Credit required; deer demo is noncommercial only. Exact licence, archive and file
hashes: art/animals/downloads_r2/source_receipts.json. No public source upload.
## Realistic Animated Bear 3D Model intake (2026-10-08)

Realistic Animated Bear 3D Model by WildMesh 3D, [original](https://sketchfab.com/3d-models/bffc3c87d2d148ff8533e1cc8a11c9f1),
[CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/).
Preserved model, maps and source rig; local fitting will adapt Quaternius motion.
Credit required; deer demo is noncommercial only. Exact licence, archive and file
hashes: art/animals/downloads_r2/source_receipts.json. No public source upload.
## WildMesh bear motion donor for wolf rest R12 (2026-10-08)

Human-authored Trans_Stand_to_Lying, Lying_Breathing_01 and Trans_Lying_to_Stand
from WildMesh 3D, Realistic Animated Bear 3D Model, CC BY4.0, adapted to the
protected realistic wolf demo (CC BY-NC4.0) for local review. Source links and
exact input hashes are in the original intake credit and source_receipts.json.
Changes: full-body rest-relative retarget, native-length paw/tail targets,
distributed neck raise/head leveling, full-pose joins and native rigid projection
before baking. Preserve complete original donor motions and original wolf skin,
rig and all84 prior actions. No toe geometry edits or source texture changes.
Original project recipes by Astra (ChatGPT Codex); public licence undecided.
No third-party model binaries are added to Git. No sprite export/installation.

## Wolf raised-head direction overlay R14 (2026-10-09)

Original neck-only overlay and preservation diagnostics by Astra (ChatGPT Codex),
directed by the author. Keep credited WildMesh wolf CC BY-NC4.0, bear motion
CC BY4.0 and Quaternius CC0 sources unchanged. Change only4 neck/head rotation
tracks in3 rest actions; hemisphere-continuous quaternion keys. No new model,
texture or motion-source import; original project recipe licence undecided.

## Upright wolf neck overlay R16 (2026-10-09)

Original elevation-target overlay, actual neck-surface preservation diagnostics
and unmodified same-camera review assembly by Astra (ChatGPT Codex), directed by
the author. Existing WildMesh wolf BY-NC4.0, WildMesh bear motion BY4.0 and
Quaternius CC0 attribution/terms retained. No new imported model/map/motion;
public original project recipe licence undecided. Sources remain private.

## Deer/stag rest prototype R4 — 2026-10-09

No new imported assets. Existing WildMesh3D deer demo CC BY-NC4.0 body/maps/rig/antlers and Quaternius CC0 Deer/Stag full Idle remain exactly credited above. Original full-body folding/contact/audit/review recipes by Astra (ChatGPT Codex), directed by project author; public recipe licence undecided. No bear lying motion or photo pixels reused. Source signatures, final native hashes and retained failures in art/animals/deer_rest_r1/REVIEW_RECEIPT.json; local previews, no public asset publication/game installation.

## Boar local personal preview only — 2026-10-09

Animated Realistic Boar – 3D Animal Model by AnimalMesh 3D, https://sketchfab.com/3d-models/f672a7fd93e84997b80a54ba30956111. Exact original archive/FBX/2maps verified; primary description explicitly permits personal use. Metadata says CC BY4.0 but conflicts with page. Use limited to local personal animation previews; NO public release, sharing or shipped sprites. art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json retains both statements and hashes. No permission to redistribute inferred. Bear remains WildMesh3D CC BY4.0 as credited above.
## Boar local personal preview only â€” 2026-10-09

Animated Realistic Boar â€“ 3D Animal Model by AnimalMesh 3D, https://sketchfab.com/3d-models/f672a7fd93e84997b80a54ba30956111. Exact original archive/FBX/2maps verified; primary description explicitly permits personal use. Metadata says CC BY4.0 but conflicts with page. Use limited to local personal animation previews; NO public release, sharing or shipped sprites. art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json retains both statements and hashes. No permission to redistribute inferred. Bear remains WildMesh3D CC BY4.0 as credited above.

## Quaternius farm pig animation donor inspection2026-10-09

Farm Animal Pack - Pig by Quaternius, CC0-1.0, https://quaternius.com/packs/farmanimal.html. Primary author page and included original licence verified before import. Exact archive/FBX/Blender/licence hashes in art/animals/native_actions_r2/PIG_INTAKE.json. Read-only donor inventory first; no asserted attack/death availability or rig compatibility. Pig geometry is not a replacement for the current boar.
## Original wildlife death effects R1 — 2026-10-09

Procedural wooden arrow/feather fins and grounded blood splatter: Astra (ChatGPT Codex), directed by the project author; exact original recipes tools/animal_death_effects_r1_prepare.py and frozen review helpers, hashes/provenance in art/animals/death_effects_r1/REVIEW_RECEIPT.json. No imported arrow/blood texture. Bear tint preserves credited WildMesh3D maps; Quaternius Pig Death donor and all five original animal licences/restrictions remain unchanged. Original project art public licensing UNDECIDED; AnimalMesh3D boar remains local personal preview only, public release BLOCKED.


## Wolf upright sit R1 recipe — 2026-10-09

Original adaptation recipe tools/wolf_sit_r1_prepare.py by Astra (ChatGPT Codex), directed by project author; public licence undecided. Uses already-credited WildMesh bear whole-body sit clips (CC BY 4.0) and protected WildMesh wolf model (CC BY-NC 4.0), with Quaternius CC0 standing pose. No new third-party sources. Donor bear anatomy is not canine acceptance; full candidate review required.
Successor recipes wolf_sit_r2_prepare/render/finalize.py and wolf_sit_r3_prepare.py plus R1 inspect/render/package/finalize.py have the same original authorship and undecided public licence. Registered before execution. R1/R2 failed fits remain preserved; numerical diagnostics are not proof of anatomy.
R4/R5/R6 preparation and R6 finalization are original successor recipes under the same authorship/licence. The complete Quaternius native canine idle is an additional12% maximum full-body motion layer with smooth zero endpoints; no generated raster frames or new imported sources.

R7 frozen successor recipes correct the R6 seated-loop endpoint and retime the complete get-up. Original authoring remains UNDECIDED; no new third-party assets or changed source licences. R6 failed continuity evidence remains preserved.
R6/R7 real-frame board assembly and continuity diagnostics are original recipes under the same authorship and undecided public licensing.

## Animal completion R1 — 2026-10-10

Original fawn juvenile-scale/head overlay/torso shader and whole-native-pose boar composite recipes by Astra (ChatGPT Codex), directed by project author. Existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 motion source retained. AnimalMesh boar remains local personal preview only; public release BLOCKED. No new third-party sources. Original public art licence UNDECIDED. Exact frozen recipes registered before use.
Original deer_leg_timing_r1_audit recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_audit.py.
Original deer_leg_timing_r1_audit_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_audit_v2.py.
Original deer_leg_timing_r1_audit_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_audit_v3.py.
Original deer_leg_timing_r1_audit_v4 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_audit_v4.py.
Original deer_leg_timing_r1_audit_v5 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_audit_v5.py.
Original deer_leg_timing_r1_build recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_build.py.
Original deer_leg_timing_r1_build_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_build_v2.py.
Original deer_leg_timing_r1_build_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_build_v3.py.
Original deer_leg_timing_r1_inspect recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_inspect.py.
Original deer_leg_timing_r1_joints recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_joints.py.
Original deer_leg_timing_r1_package recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_package.py.
Original deer_leg_timing_r1_package_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_package_v2.py.
Original deer_leg_timing_r1_package_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_package_v3.py.
Original deer_leg_timing_r1_package_v4 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_package_v4.py.
Original deer_leg_timing_r1_render recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_render.py.
Original deer_leg_timing_r1_render_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_render_v2.py.
Original deer_leg_timing_r1_render_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_render_v3.py.
Original deer_leg_timing_r1_verify recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r1_verify.py.
































Original deer_leg_timing_r2_inspect recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_inspect.py.
Original deer_leg_timing_r2_build recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_build.py.
Original deer_leg_timing_r2_death recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_death.py.
Original deer_leg_timing_r2_build_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_build_v2.py.
Original deer_leg_timing_r2_death_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_death_v2.py.
Original deer_leg_timing_r2_audit recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_audit.py.
Original deer_leg_timing_r2_render recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_render.py.
Original deer_leg_timing_r2_build_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_build_v3.py.
Original deer_leg_timing_r2_death_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_death_v3.py.
Original deer_leg_timing_r2_audit_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_audit_v2.py.
Original deer_leg_timing_r2_render_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_render_v2.py.
Original deer_leg_timing_r2_package recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_package.py.
Original deer_leg_timing_r2_package_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_package_v2.py.
Original deer_leg_timing_r2_verify recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_verify.py.
Original deer_leg_timing_r2_package_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_package_v3.py.
Original deer_leg_timing_r2_verify_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh deer CC BY-NC4.0 and Quaternius CC0 sources only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/deer_leg_timing_r2_verify_v2.py.











Original bear_inplace_r1_inspect recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_inspect.py.
Original bear_inplace_r1_build recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_build.py.
Original bear_inplace_r1_render recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_render.py.
Original bear_inplace_r1_package recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_package.py.
Original bear_inplace_r1_build_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_build_v2.py.
Original bear_inplace_r1_render_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_render_v2.py.
Original bear_inplace_r1_package_v2 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_package_v2.py.
Original bear_inplace_r1_package_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_package_v3.py.
Original bear_inplace_r1_deploy recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_deploy.py.
Original bear_inplace_r1_render_v3 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_render_v3.py.
Original bear_inplace_r1_package_v4 recipe by Astra (ChatGPT Codex), directed by project author; existing WildMesh3D Bear CC BY4.0 source only; public recipe licence UNDECIDED. Exact recipe registered before execution: tools/bear_inplace_r1_package_v4.py.
Animal native logic R1 diagnostic recipes by Astra (ChatGPT Codex), author-directed. Native SH1DE stats and retained SHCDE hunter pixels: Firefly Studios proprietary game content, read-only local private inspection; no public redistribution permission inferred. Recipe public licence UNDECIDED. Frozen tools/hunter_native_r1_preview.py and tools/sh1_bear_stats_r1_extract.py registered before execution.
Original hunter_native_r1_preview_v2 native-extraction recipe by Astra (ChatGPT Codex), directed by project author; larger stored-pivot canvas preserves all proprietary Firefly pixels for private inspection. Public recipe licence UNDECIDED. Registered before execution.
Original hunter_native_r1_preview_v3 recipe by Astra (ChatGPT Codex), author-directed; measured complete native pivot extents before canvas allocation. Firefly proprietary pixels stay local/private; recipe public licence UNDECIDED. Registered before execution.
Original hunter_native_r1_preview_v4 recipe by Astra (ChatGPT Codex), author-directed; reports observed cross-game pixel agreement without assuming exact identity. Private Firefly native inspection only; recipe public licence UNDECIDED. Registered before execution.
## R6 personal boar sprite candidate — 2026-10-13

AnimalMesh3D original boar and prior CC0 donor/effects remain exactly as credited in the verified intake records above. R6 adds a local staged sprite preview and guarded adapter research only; no public distribution and no game installation in this checkpoint. Personal-only restrictions and conflicting metadata remain unresolved for distribution. No new third-party source. Original R6 renderer wrapper/packer and diagnostic recipes by Astra (ChatGPT Codex), directed by author; public project-art licensing remains undecided. Exact staged input/output bindings: runtime/releases/animals_r6/PROVENANCE.json.
