# Original Crusader DE ground reference previews - 2026-10-06

State **PROPOSED**, local reference only. Author requested labelled previews of
the game's ground because terrain names can be confusing; exclude shrubs,
trees, bushes, animals and other placed objects. No artwork changes or install.

```text
python tools/preview_native_ground_reference_r1.py
```

Uses existing native PNG extraction/inventory in `work/legacy_terrain/crusader`
and the installed DLL located through that inventory. No new heavy extraction,
Blender render, live game, desktop action or other-session process control.
Writes ignored `work/native_ground_reference_r1` and copies both review sheets
and manifest into Downloads/**Crusader DE Ground Reference**. Native pixels are
local identification references, not committed/distributable mod assets.

## What is shown

`original_ground_types.png`: nine named ground families, in this order:

1. Earth
2. Earth and Stones
3. Scrub / Thin Scrub
4. Thick Scrub
5. Oasis Grass
6. Driven Sand
7. Beach
8. Marsh
9. Oil / Pitch

Eight ordinary families assemble four4x4 native macro patterns at their actual
Unity bottom-origin pivots and32/16px placement increments. Native4x4 table
RVA0x2d4b00, orientation2, is checked against the installed DLL before assembly.
Each displayed patch is an opaque/near-opaque192x96px centre crop enlarged
exactly2x with nearest-neighbour. All families use the same physical pixel scale.

Pitch is different:16 frames per variant are animation, not16 cut macro pieces.
Its sample repeats eight spatial variants at animation frame0, using real sprite
anchors. It identifies the material, not a claimed live native placement pattern
or playback. Source colours/alpha are untouched; alpha composition uses a common
neutral backdrop. Native extracted alpha residuals are recorded (Marsh minimum247),
and samples with substantial transparent holes are rejected below240.

`original_ground_surfaces.png`: separate terrain-only sheet for slope tops,
raised side faces, impassable rock-brush pieces and cliff-face strips. All pieces
are2x nearest-neighbour, full height preserved. These are isolated native pieces,
not assembled connected hills or cliffs. No deposits, decorative Big Rocks,
pond structures, flora or animals. Water brushes are outside this ground-only sheet.

## Verification and scope

- All536 distinct sampled native PNGs match extracted decoded-RGBA SHA-256 and
  dimensions; file byte hashes recorded independently.
- DLL macro ordering matches before composition; current DLL byte hash recorded.
- Native ground widths64px / asset PPU64 checked for each field piece.
- No recolouring, sharpening, generative imagery or source-image modifications.
- Both final sheets visually inspected: labels correspond to the inventory,
  ground families are readable, taller cliffs are not stretched or clipped.

These are representative static artwork samples, not every shade/mound/macro
variant and not screenshots. Runtime lighting is absent; the current Byzantine
installation may look different. Terrain roles/proposals and uncertainty about
some water/resource mappings remain in `terrain_style_inventory_r1.md`.
