# Rock terrain options â€” 2026-10-03

**Installed locally in 0.2.3.** The author subsequently requested getting all the
selected art ready for in-game review. Native matches are reused, missing grey
SH1 frames are imported locally, and Crusader-only large formations keep their
geometry with a grey palette treatment. Full details and verification scope:
[selected_terrain_install.md](selected_terrain_install.md).

The sections below record the earlier native-source investigation; its initial
conditional approval and unresolved-import status are historical, superseded by
the local installation above. Quarry deposits remain stock.

## Artwork inspected

| Family | Crusader DE | SH1 DE | Finding |
|---|---|---|---|
| `tile_rocks8` | 740 frames | 544 frames | Warm sandstone versus grey craggy rocks, rounded boulders and tall edge pieces |
| `tile_cliffs` | 65 frames | 65 frames | First rock-face strips are warm sandstone versus grey fractured rock; later water-like strips are separate |
| `tile_land3` | 195 frames, sparse IDs | 195 frames, sparse IDs | Grey decorative crags already present in both; quarry stone differs |
| `tile_land_and_stones` | 512 frames | 512 frames | Grey rocks with grass; previous native research did not establish where these draw |
| `rock_chips` | 32 frames | 32 frames | Debris family; not an impassable terrain substitute |

The selected visual direction is SH1 grey rock artwork, using existing Crusader
sources where verified. The full runtime mapping is not verified. Current
quarry/iron choices remain stock per DESIGN.md. Decorative crags retain Crusader's
existing grey art.

The decorative crags in `tile_land3` 1â€“32 have matching dimensions and visibly
matching designs across games (opaque RGB mean absolute difference about 1.96/255,
mean of per-frame means). They are not exact pixel copies after atlas decoding.

## Native availability audit after conditional approval

`tools/find_retained_rocks.py` compared the 544 SH1 rock frames and the first 32
rock-face cliff frames against the extracted Crusader terrain groups, including
groups other than `tile_rocks8`. To count a match it requires identical dimensions,
pivot and PPU, alpha-silhouette intersection-over-union >= 0.98, opaque RGB mean
absolute error <= 5/255 and alpha mean absolute error <= 2/255. These strict full
frame criteria tolerate atlas encoding differences without treating arbitrary
grey or brown rocks as the same artwork.

Result: **64/544 rock frames (IDs 1â€“64) have matching artwork in Crusader
`tile_land3` 1â€“32. None of the 32 grey cliff faces matched.** The matching 64 are
repeated designs/shade slots, not 64 unique rock models. The source and current
target ground anchors/PPU were also checked. Source heights differ from the
current sandstone targets, so the source rectangle/pivot must be retained.

The explicit native-source choices are in `art/terrain/rocks_selection.json`.
This is a source recipe, **not an installed runtime map**. Source reuse needs a
distinct theme Sprite for each target so duplicate source sprites cannot make
the reverse restoration table ambiguous. Group 56 must be supported by the
theme hook before these rock targets work.

Missing native matches: SH1 rock IDs 65â€“544 and grey cliff IDs 1â€“32. These were
shown from the separate SH1 DE install in the earlier preview. Importing those
missing pieces is **not inferred from the conditional native-only approval**.
Crusader's additional rock IDs 545â€“740 still need their own matching plan. Do not
silently deploy a mixture and call the full grey terrain replacement complete.

No match does not exclude unidentified unused atlas regions or unrelated asset
names; the evidence is limited to the extracted terrain families. Detailed
metrics are in ignored `work/legacy_terrain/retained_rock_matches.json`.

## Compatibility and limits

- `tile_rocks8` has 544 shared IDs, all with matching pixel ground anchors, but
  only 225 identical sprite dimensions. Preserve source rectangles/pivots rather
  than stretching or clipping to the target height.
- Crusader has **196 additional IDs, 545â€“740**. SH1 has no same-ID counterparts.
  A complete reskin must assign suitable pieces for their actual runtime roles;
  do not use modulo arithmetic or leave unrecorded sandstone fallbacks.
- Equal anchors/IDs do not establish equal slope shape, placement rules, lighting
  roles or connected-edge behavior. Native use and map-view tests remain needed.
- `tile_cliffs` has 64/65 equal sizes and anchors. **Frame 65 differs.** Do not
  blindly replace all 65 entries. The later waterfall-like strips must be kept
  separate from the rock faces after tracing their use.
- `tile_land3` combines unrelated crags, quarry stone, paving, ore and other
  objects. Never replace it as one undifferentiated rock group.
- The current runtime ground hook supports macro-land. Rock/cliff support needs
  explicit group handling and theme-only forward/reverse mappings. Native flags,
  collision, walkability, stone/iron quantities and deposits must be preserved.

### Corrections to the early terrain inventory

Fresh pixel inspection showed that some old `tile_land3` labels were wrong:

- 1â€“32 are the grey crag variants; 33 onward starts small stone piles.
- 33â€“96 contain small piles and larger quarry-like boulders; exact depletion and
  shade/state assignments still need a native trace.
- 97/105 are paving, not stone deposits.
- 239/247 show rusty ore-like clumps; 291/299 show stakes/logs, **not iron**.

These are visual observations, not a complete gameplay-ID mapping. Treat the old
1â€“40 crag and 291â€“306 iron assertions as superseded. Confirm native routing before
any resource-graphic replacement.

## Local reproduction

```powershell
python tools/research_legacy_terrain.py crusader --all-height-frames
python tools/research_legacy_terrain.py stronghold --all-height-frames
python tools/preview_rocks.py
python tools/find_retained_rocks.py --write-selection
```

Outputs under ignored `work/legacy_terrain/`:

- `rock_terrain_comparison.png`: Crusader sandstone versus SH1 grey rocks and
  cliff strips, same scale and unchanged colors. Native strips are isolated,
  not a simulation of a connected cliff in-game.
- `rock_objects_comparison.png`: existing decorative crags and separate quarry
  stone reference. Quarry replacement is not selected.
- `rock_findings.json`: counts, shared IDs, dimensions, anchor differences,
  exact preview frames and Crusader-only rock IDs.

No game or desktop app was launched. No native pixels were added to the
distributable theme. Existing ground/tree selections and installed art are intact.
