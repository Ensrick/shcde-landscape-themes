# Native ground pieces beyond the centre patches — 2026-10-06

Status: reference previews only. No new terrain exported or installed. The
approved basic-ground reference remains soil R3 at `29c682c`.

## Author direction

Keep marsh, oil/pitch and beach as they are for now. Comparing SH1 DE beach and
pitch is exploratory, not permission to replace them. Elevation surfaces must
be replaced to match our natural ground, using the approved earth texture and
the native coverage/anchors. Show the non-central pieces, especially the grassy
pieces around marsh; the previous central-patch sheet was insufficient.

## Reproduce and inspect

Run `python tools/preview_ground_variants_r1.py` after the native extracts used
by `preview_native_ground_reference_r1.py` exist. This also requires the existing
water-bank crops and metadata in sibling `crusader-de-moats/_extracted/`.
It uses Pillow/NumPy only; no Blender, game launch or installation.

Outputs are in ignored `work/ground_variants_r1/` and copied to Downloads under
`Crusader DE Ground Edges and Variants`:

| Sheet | What it shows |
|---|---|
| `marsh_other_pieces.png` | Every native Marsh single/shade/edge/interior piece, IDs 1–36 |
| `ground_other_variants.png` | Eight ground families: singles, darker singles, two edge-set samples, interior and macro samples |
| `actual_bank_edges.png` | Real one-sided/corner water-bank and sea-shore artwork |
| `sh1_beach_pitch_marsh.png` | Corresponding native IDs from separately extracted Crusader DE and SH1 DE art |

All source pixels retain their original RGB and alpha, displayed at uniform 2x
nearest-neighbour on a neutral backdrop. Native pivots are retained. This is an
isolated art reference, not a simulation of the game's lighting or tile routing.
The manifest records source and output hashes, sample IDs, comparison statistics,
and the native macro-table verification. Native land extracts are checked against
their inventories for both dimensions and decoded RGBA hashes; water crops are
checked against sprite rectangle dimensions and recorded with file hashes.

These are Firefly game assets extracted locally for reference. They are not
CC0 assets or newly authored mod art; generated reference PNGs remain ignored
and are not added to a distributable mod package.

## Findings and limits

**Marsh includes grassy-looking pieces.** Frames 1–16 and 29–36 show wet dark soil
and reeds; 17–28 show grass resembling Oasis/Thick Scrub. These match the kind
of edge appearance the author described, but isolated artwork does not establish
exact neighbour conditions. Do not report marsh boundary routing verified until
the native branch or actual map placement confirms it.

The land sheet samples offsets 0, 16, 20, 24, 28 and 88 within each 152-frame
family. The existing renderer layout calls offsets 20–27 edge variants and
28–35 interiors. **Those names are not proof of half-and-half transitions between
ground types.** Showing only macro centres hid meaningful variants; conversely,
do not claim every sample labelled edge is a cross-material boundary sprite.

Actual mixed water/land artwork is shown separately: `tile_sea8` 237–240,
269–272 and 301–304 are sandy green-water banks; 565–566, 597–598 and 629–630
show dug-earth/rocky teal-water alternatives. `tile_sea_shore` 1–4 and 25–26 show
sea-shore pieces. Their marsh-specific role remains unverified. Source context:
sibling `crusader-de-moats/docs/RESEARCH.md` and local sprite metadata.

SH1 comparison covers all 152 Beach, 128 Pitch and 152 Marsh frames. Beach and
Pitch have matching dimensions throughout; Marsh has 114 matching dimensions.
No compared same-size frame is an exact RGBA match. Mean absolute RGB differences
over mutually opaque pixels are about 6.24, 5.25 and 5.89 on a 0–255 scale.
Visually, the sampled SH1 beach is only slightly paler/cooler. The sampled SH1
pitch frames lack the conspicuous tar bubbles seen at the matching Crusader IDs;
this is not a validated equivalent animation or a selected improvement.

**These comparisons use the separate installed SH1 DE extract.** They do not
prove alternate Beach/Pitch/Marsh artwork remains inside Crusader. Previously
verified retained dry-grass/rough-ground frames 1345–1648 do not establish that
all SH1 terrain is retained. Keep this distinction in subsequent research.

## Elevation work still required

The newly approved earth has not yet replaced elevation surfaces. Existing
height-art work in `height_surfaces_r8.md` uses an older palette. Future work must:

- Use the approved R3 earth source, palette and finish for height tops/sides.
- Preserve each native rectangle, pivot and intended occupied silhouette;
  fit texture within that coverage rather than stretching the entire sprite.
- Inspect all slopes, corners, sides and cliff joins at native scale against
  adjacent flat earth. Check transparent gaps and unintended overhangs.
- Preserve routing and avoid the known SH1 blue placeholder cliff images.
- Track preview, export, installation and in-game acceptance separately.

This round supplies the missing reference views and records the direction; it
does not resolve elevation packaging or live map boundary acceptance. Backlog L-17.
