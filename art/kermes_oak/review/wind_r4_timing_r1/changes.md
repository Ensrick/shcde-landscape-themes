# Oak gust timing R1 — PROPOSED review

Author,2026-10-08: “Gust is a little fast, the baby trees?”

The gust preview now takes3.5 seconds rather than2.5 seconds per traversal:
1.4× frame delays, approximately29% lower playback speed. Sway strength,
poses, direction, pixels and the R4 scene are unchanged. The helper parses
GIF blocks and modifies only Graphic Control Extension delay bytes; every
decoded frame and closed-loop endpoint is verified identical.

Baby trees are already present: sapling, young, medium and mature were rendered
with the authored wind at all four map rotations. Their normal-wind review is
`../wind_r4/wind_all_growth.gif`; the preview shows all four stages at once.
Normal timing and all growth geometry remain unchanged in this timing round.

Reproduce with bundled Python `tools/retime_oak_gust_r1.py`. Registry/receipt
checks run before input use. Inputs, delays and decoded-pixel checks are in
`review.json`. The prior fast GIF remains in R4 as feedback evidence.

This changes review playback only. No native animation clock, native tables,
sprite export, runtime DLL, game file or installation changed. Carry an approved
slower gust target into the actual playback/export path and verify its native
timing before declaring it fixed in game. L-26 remains open, including the
other two complete oak shape banks and stable per-tree selection.
