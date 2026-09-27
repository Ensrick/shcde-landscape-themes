# Ground frame render pipeline (tile_land_macros)

Proof of concept, 2026-09-27. Renders Byzantine replacements for the 152-frame ground blocks.

## Run

```
py -3 tools/frame_specs.py <crusader-de-moats>/_extracted/sprites/tile_land_macros.json   # once
pwsh -File tools/run_blender.ps1 -Type oasis        # Blender 5.2, background, below-normal priority
py -3 tools/finish_frames.py oasis                   # -> build/themes/byzantine/tile_land_macros/<id>.png + manifest.json
py -3 tools/contact_sheet.py oasis <stock crops dir> # -> work/sheets/oasis.png (stock vs theme + a 12x12 field)
```

Types: `oasis` (457-608), `earth` (305-456), `thick_scrub` (1193-1344), `scrub` (761-912),
`earth_stones` (153-304). Sources are the author downloads extracted to `assets_src/` (not in git).

## Frame geometry (measured from the atlas, no stock pixels used)

- Every frame is 64 px wide with the stock frame's height and pivot (`tools/tile_land_macros_specs.json`).
- The ground diamond sits at the bottom of the frame: row widths from the bottom 4, 8 .. 60, 64, 64,
  60 .. 4 (32 rows). Anything above is overhang. The lower half is clipped to the diamond; the upper
  half may overhang onto the tiles drawn before it.
- View: orthographic, 30 degrees down, 45 degrees azimuth; 1 tile = 1 m; 45.25 px/m across, 39.2 px per
  metre of height.

## Block layout (FUN_1800650c0 + tables DAT_1802d4900/4a00/4b00 in CrusaderDE.dll)

| Offsets | Use | How it is rendered |
|---|---|---|
| 0-19 | singles, 5 shades x 4 (shade 3..7) | raised dome, darkened by the stock shade ratio 1.02/0.93/0.88/0.77/0.68 |
| 20-35 | shade-2 singles (20-27 edge, 28-35 interior) | raised dome |
| 36-51, 52-87, 88-151 | 2x2, 3x3, 4x4 macros, 4 patterns each | one continuous patch per pattern, cut per tile |

Dome height is solved per frame so the dome top sits 4 px under the stock frame top, scaled by the
type's `dome_k` (scrub 0.25, thick scrub 0.7, others 1.0) so sparse types do not turn into bare
cones. Domes use
upward normals so they shade like flat ground (a tuft, not a lit hill).

Macro pieces are numbered in draw order: sorted by (row + col, row), with the table row for the
default view rotation being the identity for 2x2. The left/right mirror (piece 1 of a 2x2 on the
right or the left) is **inferred**, not read from code: the stock macros are not seam-continuous
in either orientation (seam/interior gradient ratio 1.2-1.5 both ways), and `+1` (screen x =
32 * (col - row)) scored better on most blocks and looked cleaner. If macros show seams in game, flip
the sign in `tile_world`/`frame_px` (render) and `compose` (contact sheet).

## Per tile

Every tile of a group is rendered on its own: all group geometry casts shadows, only the tile's own
ground and scatter are camera-visible, so no tile has holes where a neighbour would overlap it.
Scatter is rooted inside the tile. Grass taller than the stock frame is flattened to at most 50 % and
then clipped at the frame top (full flattening left a pale spot at every apex). Overhang pixels are
pulled to the frame's ground colour and thinned, which removed the pale fringe along back edges.

## Author feedback round 1 (2026-09-27)

1. Brightness: flat macros are brought to the stock mean luminance x1.03 per type with a gain of at
   most 1.15 plus a gamma lift. The 36 singles get their own gain to their own stock mean x1.03.
2. Grass: sparse, small single tufts (mid/small/tiny variants, 2-12 per tile by type), with the base
   ground showing through.
3. Earth and Stones: 0-1 stone per tile, 0.4-0.6 m, warm tan limestone.
4. Flat-field correction: macro-frame rims came out about 4 % brighter than the interior, which drew a
   faint diamond grid. Each block's average diamond pattern is divided out. Isolated near-black
   pixels are refilled from their neighbours.

## Known gaps

- Stock macro corner frames carry vertical "flaps" (for example 360, 364, 369, 402, 406); their purpose is
  unknown and they are not reproduced.
- The field view still shows faint light specks at some tile apexes on oasis, and faint diagonal
  tile-edge lines on scrub and earth-and-stones.
- Stones (earth and stones) are kept fully inside their tile. A stone that crosses a back edge shows
  its buried, shadowed underside, because the neighbour's ground is not drawn in that frame.
