# Terrain resumed after the pause checkpoint, 2026-10-05

**Superseded by author correction later2026-10-05:** houses are paused. Start
bare Earth from the downloaded Dirt material, without grass; see dirt_earth_r1.md.
The rocky comparison below is withdrawn: it mixed terrain categories and
presented the existing Driven Sand replacement's flat appearance as proposed.
Keep these candidates as historical references, not current work or acceptance.

State: **PROPOSED**, not installed. No game launched or desktop used.
Evidence: ignored `work/terrain_resume_2026_10_05/` and
`work/oasis_all_sizes_r7/`. Frozen installed art is still the pause checkpoint.

## Author's current direction

- Green Oasis: "I didn't even notice the new plants on it. The other two
  grasses look good." Preserve accepted Thin/Thick Scrub.
- Default ground: "a ground texture that's not so sandy" and "a more grassy
  default ground" blending with dry grass. Avoid rebuilding accepted terrain
  unnecessarily; compare a shared grass surface first.
- Rocky ground: "those obnoxious raised lump tiles too". Flat surface variants
  should use the accepted rocky texture, not raised native mound silhouettes.
- Continue houses one at a time; F04 is next, followed by F22/F19. House
  footprint material must eventually follow the accepted default terrain.

## Installed audit: PASS

`preview_terrain_resume_2026_10_05.py --game <game-folder>` checked all613
pause art receipt files against actual installed bytes: zero missing and zero
hash mismatches. Last game log loaded760 main frames,2468 supplemental entries,
112 house pieces and2820 reversible mappings without missing/wrong-size textures.
This establishes installation/loading, not visual quality or brush coverage.

Oasis palette was installed for all152 frames, but plants only for545-608
(64 pieces making four4x4 patches). Singles and2x2/3x3 variants457-544 were
bare,88 frames. This coverage defect can explain absent plants on narrow or
small painted areas. It does not prove which variants the author was viewing.

## Missing Oasis coverage: complete proposed88 frames

Tools: `complete_oasis_plant_coverage_r7.py --prepare`, then headless Blender
`render_oasis_plant_coverage_r7.py -- --samples24`, then run the completer
without arguments. Same actual grass meshes, material calibration, contrast,
camera, pixel treatment, blade height and six-clump average as approved R6.
Do not overwrite its existing64 frames. The new88 plus old64 cover all152.

Scatter is periodic over the appropriate1x1/2x2/3x3 patch; its size/variant is
decoded from the native152-frame layout. Four-pixel supersampling uses the
existing strongest-alpha sample and alpha-aware sharpening. Expanded rects
retain all blade silhouettes, with native ground anchors compensated by pivot.

Checks PASS for all88: visible new plant pixels; no render touches canvas edge;
no old base alpha removed; old RGBA unchanged outside plants. Preview:
`work/oasis_all_sizes_r7/oasis_missing_variants.png` (bare above/plants below).
The first36 underlying native mound surfaces are preserved in this Oasis
coverage round; it does not claim to flatten them. No deployment yet.

## Grassier default preview

The proposed64 complete4x4 default frames reuse75% of the accepted Thin Scrub
base surface and25% of the current flat Earth soil at coincident ground pixels.
Existing actual3D brown Earth blades remain unchanged. No generated perspective,
resampling/warp, raised shingle geometry or guessed grass painting is used.
This is a deterministic local native-pixel surface candidate, not a new
downloaded ground material. Inputs and hashes are in audit_and_recipe.json.

`terrain_family_comparison.png`: top left installed Earth; top middle proposed
grassier default; top right unchanged Thin. Bottom: installed Oasis, unchanged
Thick, existing flat rocky macro surface. This demonstrates palette affinity
only. Mixed-terrain transition art, all smaller default frames and house
underlays are pending. No claim that every seam is solved. Not installed.

## Flat rocky preview

36 proposed609-644 replacements use unchanged64x32 flat rocky macro donor
pieces from697-760, with their original pivots. Donors with33px or taller rects
are excluded. No mound image is vertically compressed or distorted. Existing
larger rocky macro patterns stay unchanged. This deliberately replaces the
raised singles/variants with flat diamonds; their original sprite heights are
not retained. Runtime imports support changed rects with compensated pivots.

`flat_rocky_comparison.png`: installed mound/single variants left; proposed flat
alternatives right. Repeated-donor seams and variation still need author review.
This is staged preview art, not installed. Source donors must also be recorded
in a final package manifest before installation; the candidate folder is not a
standalone deployment package.

## House F04

Latest preview remains sibling
`byzantine-building-preview/hovels_nano_candidates_r1/F04_rear_alignment_r5/F04_review.png`.
It matches the pause-installed original-art layer: uniform212px width,75/201
position, stairs included in footing, full opaque Earth backing. No new house
geometry change this round. Its backing is still the older sandy default; if
the new default is approved, update the backing without moving the house.
