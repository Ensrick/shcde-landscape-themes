# Bare Dirt Earth reset —2026-10-05

**Rejected appearance, preserved reference:** the author reported repeating
tiles. The one-metre material repeat was the cause; the alpha checks below did
not test it. See [R2 correction](dirt_earth_r2.md) for the current preview.

State: **PROPOSED**, not installed. Houses are paused until terrain is solved.

## Current author direction

"Start from square1 and get a better ground cover for the default earth
without any grass on it to start. Keep what we have for reference."
Use the downloaded Dirt4K blend and give it a sun-soaked look.

This supersedes the Thin-Scrub/Earth mixture from terrain_resume_2026-10-05.md.
Its previous rocky comparison was also withdrawn: it mixed terrain categories
and presented the existing Driven Sand replacement's flat appearance as new.
Do not use that comparison as an installed-state reference or an approved fix.
The raised rocky-tile complaint remains open, with correct target verification
required before touching any rock/sand group. No rock assets changed here.

## Source and preservation

Author download: dirt_4k.blend.zip, SHA-256
03b7a5da241198472007693f7fb10bd94c8ceb97214c829a6f2b6ccf3ab1b618.
Original archive is untouched. Ignored source copy: assets_src/dirt_4k/.
Actual material is appended from the blend; no substitute material is used.

[Poly Haven Dirt](https://polyhaven.com/a/dirt), Charlotte Baglioni, CC0.
Verified official asset/license page2026-10-05. Local diffuse MD5 matches
official files API:4acf5dfa053d382b7e2ece3c684e7c48. CREDITS.md records it.

work/dirt_earth_r1/reference/ preserves all152 currently installed Earth
images, including the expanded supplemental macro replacements, with their
actual pivots and hashes. The snapshot is never overwritten. Other existing
terrain and every prior review folder remain preserved. Runtime files and
the installed theme are unchanged.

## Rendering procedure

Run tools/finish_dirt_earth_r1.py --snapshot --game <game-folder> first.
Headless Blender runs tools/render_dirt_earth_r1.py with --type earth
--samples32. Then run the finisher with --game, without --snapshot.

Renderer appends the source material and resolves its relative image paths.
All texture samplers use continuous world coordinates. Source physical width
is2m; the preview's explicit visual repeat is1m, so single/macro variants
share texture boundary phase. Integer world origins prevent arbitrary
per-tile brown shifts. This first bare baseline deliberately has no additional
random colour/density variation. Source images/material file remain unmodified.

Every tile is one flat four-vertex plane, Z=0. No grass objects, displaced
geometry, bump-shaped mounds or raised shingles. Source micro-normal strength
is0.3, to retain dirt grain without deep wet-looking relief. Original source
roughness is retained; specular IOR level0.18. Camera: orthographic30-degree
elevation,45-degree orientation,2:1 projection, fourfold supersampling,
Cycles32 samples, Standard view transform. Same angle as established terrain.

Two looks,152 frames each:

| Look | Sun energy | World strength | World colour, linearRGB |
|---|---:|---:|---|
| Standard/source light |0.9|1.4|0.62,0.68,0.78|
| Sun-soaked |1.8|1.65|0.78,0.75,0.68|

Sun direction is unchanged:40-degree Euler X,-72-degree Euler Z. Brightness
comes from actual light/world settings, not a sprite LUT. Soil grain is in
the human-authored material. No baked grass from prior terrain is included.

Final native pieces are cropped from one continuous8x8 ground render per look,
after a single downsample to512x256. This keeps material sampling continuous
within the complete macro patches and avoids separately filtered tile edges.
Individual debug renders are preserved, but are not the final frame source.
Finishing produces64x32 pieces. It enforces the complete flat native
diamond alpha; anti-aliased border colour is copied from the nearest original
opaque dirt pixel to avoid black gaps/halos. Pivot is0.5,16.5/32; PPU64.
These flat replacements intentionally do not retain older raised-sprite rect
heights; final import must use the new dimensions AND compensated pivots.

## Review and checks

work/dirt_earth_r1/dirt_earth_comparison.png: installed reference left,
standard dirt centre, sun-soaked right. Bottom row tests single-tile variants;
top row uses complete macro patches. Native grain is shown without artificial
detail painting. This is the first material/lighting review, not in-game
acceptance and not proof that mixed brush transitions are finished.

304 frames checked: zero holes in the fixed flat ground diamond, all pixels
outside it transparent, four-vertex flat geometry, zero grass objects. Source
hashes and lighting recipe are in render_manifest.json. Generated outputs are
ignored. Downloads copies: Byzantine Bare Dirt Earth R1.

Next: author review of bare Earth colour, brightness and grain. Adjust this
single baseline before grass or other ground materials. Then verify tile joins,
native brush routing, normal/height equivalents and terrain-family transitions.
House placement resumes only after terrain; then update house underlays to the
accepted Earth texture without moving the approved houses.
