# Retained dry grass and rough earth â€” 2026-10-03

Status: **installed locally in 0.2.3** after the author requested getting the
selected set ready. Thin scrub uses pale straw, thick scrub golden grass, Oasis
full green grass, and Driven Sand retained rough earth. Source heights/pivots
are preserved. See [selected_terrain_install.md](selected_terrain_install.md).

The earlier research and comparison notes below are retained as provenance;
the implementation limitations described there were resolved by the supplemental
terrain loader. The extra foliage_r4b sheen proposal remains unapproved.

## Findings

Both installed games contain `tile_land_macros` with 1,648 frames. Crusader DE has
two useful final 152-frame blocks:

| Source frames in Crusader DE | Appearance | Candidate use |
|---|---|---|
| 1345â€“1496 | Dirt grass: yellow/olive tufts over darker soil, small stones | Not the separate grass requested; do not install as the selected grass |
| 1497â€“1648 | Rough brown ground, pale stones, sparse dry vegetation | Appearance approved; proposed Driven Sand replacement, target 609â€“760; not installed |

The earlier claim that Crusader DE contains **no SH1 terrain** was too broad.
These blocks visually match the corresponding SH1 DE blocks. All 152 dimensions
in each block match between games. They are **not pixel-identical**: mean absolute
RGB differences on opaque pixels are 2.849/255 for dry grass and 2.577/255 for rough
earth (mean of per-frame means). Small differences are consistent with different
texture encoding, but the cause has not been established. Use the versions already
in Crusader DE; SH1 DE need not become a runtime dependency.

Previous native research found neither block referenced by the two traced ground
derivation functions. That does not prove that no other native path ever uses them.
The visual comparison confirms matching SH1 art; it does not independently prove
their SH1 elevation thresholds or all SH1 runtime uses.

## Frame compatibility

The checks below still describe the earlier dirt-grass candidate; they are not
approval to install it.

For both candidate mappings, all 152 frame pairs share:

- 64-pixel width and 64 pixels per Unity unit;
- matching bottom-origin ground anchors within 0.001 pixel;
- the native 152-frame arrangement of shaded singles and 2Ã—2/3Ã—3/4Ã—4 macro pieces.

Heights differ: only 69 of 152 Earth/dry-grass pairs, and 63 of 152
sand/rough-earth pairs, share the same rectangle dimensions. Retain the **source
rectangle and source pivot**. Do not stretch or crop the taller tufts to fit the
target frame. The existing PNG loader enforces the target dimensions and therefore
cannot accept these as naÃ¯vely renamed files.

The preview uses all four 4Ã—4 patterns, with the same field layout on both sides.
Its diagonal piece order is checked against the installed native macro lookup
tables at RVAs `0x2d4900`, `0x2d4a00`, `0x2d4b00`, orientation index 2. The script
fails if those version-specific tables no longer match. `findings.json` records
the DLL hash and the table values used. This is an offline appearance check, not
proof of in-game rendering at every elevation or camera orientation.

The current custom dry-grass files in the comparison were checked against the
installed theme: **152/152 exact file hashes matched**.

## Implementation path after review

1. Add native source-frame references to the theme manifest/runtime. For each
   target, create a distinct theme sprite using the retained source texture,
   rectangle, pixel scale and pivot. No native pixels need to be shipped.
2. Keep theme sprites distinct per target so the existing reverse lookup restores
   exactly the original sprite. Do not mutate global sprite arrays, native sprite
   metadata, or shared textures.
3. Preserve the map's semantic ground flags, height, lighting and fertility. Rough
   **surface** art does not turn the ground into impassable `tile_rocks8` rocks.
4. Limit replacements to maps whose saved theme is Byzantine. Verify Desert
   restoration, fresh-map defaults, save/load, camera rotations, brush edits,
   building placement/removal and the shaded/slope variants.

This mapping would reuse the high-terrain **art** on the existing ground types.
It would not restore SH1's automatic elevation-based surface selection. If the
author wants dry grass and rock selected by elevation, add an explicit theme-only
selection policy using the actual tile's height/type, and a reliable restoration
path for cached tiles. A sprite-only lookup cannot distinguish two tiles with the
same native sprite but different heights. Do not silently rewrite native map
types or affect farm/building rules to obtain the visual change.

Raised terrain sides also use separate groups (`tile_land8`, `tile_chevrons`,
etc.). These two macro sets alone are not a complete elevated-terrain reskin.
`tile_land_and_stones` contains additional rocky slope art worth inspecting if
the author wants that scope; its original runtime use remains unverified.

## Reproduce / review

Run from the repository using a Python with Pillow/NumPy; extraction uses the
local UnityPy dependency tree in `../ranger-sprite-prototype/.deps`:

```powershell
python tools/research_legacy_terrain.py crusader
python tools/research_legacy_terrain.py stronghold
python tools/preview_legacy_terrain.py
```

Ignored local outputs in `work/legacy_terrain/`:

- `terrain_comparison.png`: current dry grass vs retained dry grass; sand vs
  retained rough earth. Unmodified colors, identical scale, no runtime lighting.
- `terrain_frame_details.png`: representative single/slope and macro pieces.
- `findings.json`: provenance metrics, 304 mapping entries, geometry checks and
  verified native table data.
- `crusader/inventory.json`, `stronghold/inventory.json`: source paths,
  dimensions/pivots, RGBA and alpha hashes; native crops under those folders.

Native crops/previews stay in ignored `work/`; none were added to the distributable
theme. Installed LandscapeThemes remains 0.2.2 / forest_r3.

## Follow-up: the separate fuller grass sets

The installed **Stronghold 1 DE** has two visibly distinct full grass blocks:

| SH1 DE macro frames | Preview label | Crusader's corresponding slots |
|---|---|---|
| 609â€“760 | A: golden grass | Driven Sand |
| 761â€“912 | B: pale / straw-colored grass | Scrub |

Both have 152 frames. In both sets, all 152 widths, pixels-per-unit values and
bottom-origin anchors match the target Crusader Earth frame sequence. Preserve
their own sprite heights/pivots if imported. The native macro piece arrangement
produces coherent grass fields in the offline preview. Exact SH1 gameplay brush
names and elevation thresholds are not established by this visual inspection.

**Source distinction:** these fuller sets have been found in SH1 DE, not in
Crusader's registered terrain sprites. The follow-up scanned:

- all terrain-like Sprite/Texture2D names in Crusader `resources.assets`;
- every macro block and every extracted frame of `tile_land8`,
  `tile_land_and_stones`, `tile_chevrons` and `tile_rocks8` (contact sheets sampled
  eight shade/shape variants in every band of the first two families);
- Sprite/Texture2D/SpriteAtlas names in `globalgamemanagers.assets`,
  `sharedassets0.assets`, `sharedassets1.assets`. No additional named terrain set
  appeared; the eight terrain-keyword hits in the last file were menu backgrounds.

This does not rule out unidentified pixels or resources under unrelated names.
Do not claim that these SH1 grass blocks are available through a Crusader native
frame remap. Using them would need a local extraction/import path from SH1 DE,
unless another Crusader source is found. Nothing has been imported or deployed.

Reproduce the expanded research and new comparison:

```powershell
python tools/research_legacy_terrain.py crusader --all-height-frames --scan-containers
python tools/preview_other_grass.py
```

`work/legacy_terrain/other_grass_comparison.png` shows A and B with untouched
colors, identical layout and scale. `other_grass_findings.json` records checks;
`crusader/other_containers.json` records the additional container inventory.

### Confirmed allocation after the grass preview

The author selected **B, pale straw grass, for thin scrub** and **A, golden grass,
for thick scrub**. This supersedes the earlier tentative Earth mapping; do not
replace Earth with either set by assumption.

| Destination brush | Source game and frames | Destination SHCDE frames | Deployment |
|---|---|---|---|
| Thin / light Scrub | SH1 DE 761â€“912 (pale straw) | 761â€“912 | Installed 0.2.3 |
| Thick Scrub | SH1 DE 609â€“760 (golden) | 1193â€“1344 | Installed 0.2.3 |
| Oasis Grass (fertile ground) | SH1 DE 305â€“456 (full green) | 457â€“608 | Installed 0.2.3 |
| Driven Sand | SHCDE 1497â€“1648 (rough earth) | 609â€“760 | Installed 0.2.3 |

All are `tile_land_macros`; preserve offsets within each 152-frame block, source
geometry, native ground flags and map-scoped restoration. Recheck source/target
geometry for these actual destination blocks during import, not just the earlier
Earth compatibility comparison. No gameplay fertility changes are requested.

### Additional green grass preview

The author asked whether another grass exists. Two more SH1 DE blocks are shown
in `work/legacy_terrain/green_grass_comparison.png`:

- **Full green grass:** SH1 DE 305â€“456; longer upright blades, relatively continuous cover.
- **Short, patchy green ground cover:** SH1 DE 457â€“608; low green texture and exposed soil.

These labels describe the pixels, not verified SH1 brush names. Both have 152
frames. The author selected **full green grass** after the suggestion to use it
for fertile Oasis ground; the short patchy cover remains unselected. The full green set is installed in 0.2.3; the patchy set is unselected. Crusader's corresponding slots contain different Earth and Oasis art.
The preview does not imply these full SH1 sets were discovered as retained
Crusader frames. Fertility follows the original Oasis destination, not the source
art's SH1 frame IDs.

Reproduce with `python tools/preview_other_grass.py --greens`. It assembles the
four 4Ã—4 patterns with unchanged source colors and records geometry checks in
`work/legacy_terrain/green_grass_findings.json`.

The approved four-block selection is recorded without native pixels in
`art/terrain/selection.json`. It is the source recipe; the installed table is generated under build/themes/byzantine/terrain. `work/legacy_terrain/selected_terrain_checks.json` records geometry
checks for all 608 frames against their actual selected destination blocks.

## Other landscape art

The author approved the much darker intact olive preview before this investigation.
Its source-relative sRGB RGB gains are `(0.546, 0.574, 0.560)`, alpha unchanged;
see `art/trees/review/olive_r5/`. It is installed in 0.2.3 and scoped to Byzantine maps. Frames 62/112 must not be called young growth: their states remain
unverified; the author identified the earlier alleged younger frame as cut down.
The separate pine/cypress stronger-sheen preview in `foliage_r4b` also remains
uninstalled and has not been explicitly approved.
