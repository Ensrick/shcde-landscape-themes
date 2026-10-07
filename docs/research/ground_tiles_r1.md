# Complete ground-only tileset candidate R1 — 2026-10-06

Candidate-state record: **PROPOSED** at export. See the dated installation
section below for the current deployment state; in-game acceptance is separate. Author assigned the full
terrain-tile task, excluding objects, animals, trees, buildings and separately
placed plants. Use the approved basic ground, and replace only appropriate land
portions in mixed edges. Marsh, pitch, beach and water portions must remain as
they are. The unused alternative macro terrain is established as retained
inside Crusader; preserve those source blocks. This does not imply every SH1
asset from the separate game is retained.

## Inputs and output scope

The approved R3 appearance is `29c682c`. All five native-resolution 512x256
fields are byte-hash checked against `work/terrain_soil_r3/manifest.json` before
use. Their original licensed source assets are checked with
`check_asset_provenance.py` against the existing registry and CREDITS. No new
download, generated raster image, material, geometry or lighting render is used.

| Native target | Candidate treatment | Frames |
|---|---|---:|
| GM55 Earth 305–456 | Approved Earth2% field | 152 |
| GM55 Earth and Stones 153–304 | Approved Rocky5% field | 152 |
| GM55 Thin Scrub 761–912 | Approved Thin30% field | 152 |
| GM55 Thick Scrub 1193–1344 | Approved Thick60% field | 152 |
| GM55 Oasis 457–608 | Approved Oasis90% field | 152 |
| GM55 Driven 609–760 | Approved Rocky5% field, separate single phases | 152 |
| GM2 slope tops, tile_land8 1–512 | Approved earth detail in native slope silhouettes | 512 |
| GM3 raised sides, tile_chevrons 1–512 | Same earth detail; no baked upright grass on vertical faces | 512 |
| GM5 green-water sandy banks | Conservative land-only candidate edit | 13 |

**1,949 new candidate frames.** Driven and Earth-and-Stones share the approved
Rocky material in this first full candidate; the prior finer-gravel suggestion
was not an approved sixth material. This is a proposed runtime assignment, not
a claim the earlier five-field preview approved every native brush mapping.

Keep all 432 Marsh/Beach/Pitch macro frames and all 304 unused retained macro
frames out of the replacement table. Preserve the existing rock/cliff package
and all resources, crags, unassigned mixed ground groups and water/shore frames
outside the 13 bank edits. The coverage ledger has 5,179 excluded frame records;
it is a per-frame disposition inventory, not proof every frame is used natively.
Farms, structure floors and engineer pitch-trap sprites are structure-owned art,
not new base terrain here; keep their existing graphics and behaviour.

## Reproduce

From the landscape repository root, with Python/Pillow/NumPy and the existing
native extracts available:

```text
python tools/build_ground_tiles_r1.py
python tools/check_ground_tiles_r1.py
python tools/package_ground_tiles_r1.py
```

Candidate frames, masks, ten-column supplemental table, manifest and checks:
`work/ground_tiles_r1/final_candidate/`. Review PNGs also copy to Downloads under
`Byzantine Ground Tiles R1`. Earlier preliminary outputs at the round root are
superseded; do not deploy them. The default commands above use final_candidate.

The package command stages a **ground-only partial theme** at
`work/ground_tiles_r1/theme_candidate/` using the existing package as preservation
input. It does not edit `build/themes/byzantine`, the game or any runtime source.
Its root table has 912 macro frames; its supplemental table has 1,809 frames,
including all 772 existing rock/cliff rows unchanged. Total 2,721 ground mappings.
The existing olive atlas is a byte-identical installer dependency, linked locally
to avoid another large copy; it is not new object work. Trees/buildings are not
copied and must stay at their existing versions during integration.

Existing preserved package input must match its own manifest hashes. Package
destinations fail rather than overwriting different bytes. For a new candidate,
use a new round instead of silently replacing an already reviewed package.
Outputs derived from Firefly art remain ignored/local-only; do not publish them
as CC0 or add them to a redistributable package. The release policy is unchanged.

## Method and preservation rules

- Sample approved finished RGB at native resolution, with no per-tile sharpening,
  new global grading, AI perspective changes or multiple downsampling steps.
  Each cut macro shares a continuous source lookup. Whole native canvas and base
  pivot are retained, while flat mounds become a fully opaque flat diamond with
  transparent upper padding. Existing darker-single slots get a 0.86 multiplier.
- Native 2x2, 3x3 and 4x4 layouts are explicit. Verify the four actual native
  4x4 orientation tables at RVA 0x2d4b00; do not invent the piece order.
- Slope tops map each native opaque column to the corresponding flat-diamond
  span. Raised sides sample earth at native grain scale, not by stretching one
  tiny texture down the entire face. Retain native broad relief only through
  alpha-normalized low-pass luminance; exclude the old sandy colour/grain.
- Preserve every elevation alpha byte and original rectangle/pivot/PPU. Use the
  Crusader silhouettes, not the known SH1 blue placeholder cliff. Existing grey
  rock/cliff rows stay unchanged; no new cliff art is synthesized here.
- Vertical sides use nearby exposed-earth pixels from the approved field's
  rendered coverage mask, so tiny 3D blades do not appear growing upright on a
  vertical soil face. Flat approved pixels remain unchanged by that cleanup.
- Bank candidates are GM5 237–240, 269–272, 301–304 and 333. Edit only sufficiently
  warm, opaque soil, erode that mask one pixel, and feather its confidence.
  Emit the mask; keep alpha and every zero-mask RGBA pixel byte-identical.
  This conservative colour classification is not perfect semantic segmentation.
  Inspect the mask as well as the picture before integrating.
- Teal bank pieces 565–632/661 contain embedded boulders. An initial wider mask
  affected those rocks; that probe was rejected. All these frames remain intact
  in final_candidate. Do not restore the preliminary 26-bank export.

## Checks and inspected evidence

`checks.json` passes all 1,949 target hashes/sizes, unique IDs/table rows and frozen
inputs. It verifies 912 fully covered flat diamonds with no raised soil, all
1,024 exact elevation alpha silhouettes/anchors, all four native 4x4 orientation
tables, and 72 cut macro groups. 1,176 overlapping piece pairs agree exactly
over 30,768 pixels. Mixed independent singles/materials have 97,344 fully opaque
interior pixels, with no holes.

All 23,233 protected bank pixels are identical; 3,391 pixels change. Every
green/blue-toned native bank pixel is unchanged. This check is a colour-rule
test, not independent semantic ground truth. All excluded frames are absent
from the new mapping table. Inspect `all_bank_masks_review.png` for every edited
bank, `bank_preservation_review.png` for protected rocky bank examples,
`flat_ground_review.png`, `mixed_families_review.png` and `elevation_review.png`.
All these sheets were inspected locally; author appearance review is pending.

Finite approved fields are sampled away from their outer boundaries. This is
still not a fresh production overscan render, a large native map screenshot,
or live proof of every transition/routing branch. Numeric checks do not certify
appearance, plausible slope texture, varied large-area patterns or game loading.

## Remaining before in-game readiness

1. Author review of the new bank/elevation appearance and mixed-family joins;
   refine especially elevation detail and any noticeable macro repetition.
2. Integrate from a scoped commit into the existing private per-map system.
   `TerrainArt` currently excludes GM5 and `TileSwap.Draw` excludes file5: both
   must explicitly support these bank frames. No global SE atlas overrides.
3. Remove the old 608 supplemental GM55 imports and old 1,024 height rows when
   using the new tables, so older SH1 grass cannot overwrite the new root art.
   Preserve all 772 rock/cliff rows, object sidecars and resource graphics.
4. Update installer/audit assumptions from 2,404 supplemental entries to 1,809,
   root macro entries to 912, total ground mappings to 2,721 (2,833 including
   the unchanged 112 hovel mappings). Current dirty runtime files were not edited.
5. Commit/bump the actual plugin, install with the game closed and receipt/rollback,
   then author tests all map orientations, slopes, mixed borders and switching
   Desert/back. No game launch or desktop control from this chat.

Backlog L-17 tracks the complete terrain task; it remains open. This round is
the first complete disposition/export candidate, not a completed installation.


## Approved installation — 2026-10-07

Author: “Ok ok. I like it. Install and we'll see in-game”. Approval covers the
current R1 review sheets. This supersedes the appearance-review blocker above.

Runtime 0.2.7 is staged in `runtime/releases/ground_r1/`. It freezes the existing
0.2.6 runtime without rewriting shared dirty source files; inherited byte hashes
are in `baseline_sources.json`. Only bank support, optional audit counts and
version declarations change. Offline compilation passes with zero warnings and
zero errors. The optional live audit has not run and is not required for this
installation; the author tests in game.

`tools/install_ground_tiles_r1.ps1` builds a git export of this committed source,
checks the frozen candidate and package manifest hashes, verifies that all 772
retained rock/cliff rows still match the live package, then preserves the actual
installed trees, houses, olive atlas and other object files. The whole previous
plugin is moved into a verified rollback backup. The generated receipt is
`runtime/out/ground-r1-installed.json`, superseding the older canonical receipt
for this release. Run the same installer with `-Rollback` to restore the backup
with the game closed. No game launch, desktop control or other plugin write.

State before running the installer: **staged**. The receipt and the subsequent
installation record establish INSTALLED; they do not establish ACCEPTED.


## Installed record — 2026-10-06 (23:59 America/Chicago)

State **INSTALLED**, backlog **QA**, in-game acceptance pending. Installed from
`960ec39d4f786b461158ab52f5683b4bc33b6f71`, version **0.2.7**. The committed
snapshot build completed with zero warnings/errors. All **2,805 installed
files** match the full staged hashes; an independent rehash verified both the
installed plugin and the complete prior-plugin backup. **142 object/other
files** are unchanged, including live trees, houses and olive art. All 772
retained rock/cliff rows and their PNGs match the previous live package.

The installed root table has **912** macros; the supplemental table has **1,809**
entries: GM2 512, GM3 512, GM5 13, GM56 740, GM9 32. This replaces the old
supplemental macro imports so they cannot override the approved R1 soil.
Marsh, pitch, beach and the other water/unused ground frames remain native.
No game was launched and no other plugin or configuration file was written.

Live receipt: `runtime/out/ground-r1-installed.json` (generated, authoritative).
Backup: `runtime/backups/20261006-235830-ground-r1-install/plugin`.
DLL SHA-256: `598d27b0d7beb1436157d2e48906096b2e8b6e9f047cc32c3928dbbfdba6bafb`.
The installer recorded **1352** unrelated plugin/config length-time
fingerprints with **zero** observed changes. These fingerprints are a scoped
write check; they are not a full content hash audit of every other plugin.

Author test checklist:

1. Enable Byzantine on a test map; compare Earth, Earth/Stones, Thin Scrub,
   Thick Scrub, Oasis and Driven. Check sparse/medium/lush coverage and soil tone.
2. Mix the brushes side-by-side and inspect large flat areas in each map view.
   Look for gaps, seams, raised soil, obvious repeats or grass reverting to SH1.
3. Raise/lower terrain: inspect slope tops and vertical sides for full coverage,
   no blue/missing texture, and plausible relief matching the new Earth.
4. Check sandy water banks against native marsh, pitch and beach; confirm that
   water and embedded coastal rocks remain intact.
5. Switch Desert/back, save/reload the Byzantine map and load an ordinary map.
   Check that the theme stays per-map and original terrain restores correctly.

Game draw routing, visual joins and map-save acceptance still require that review.
