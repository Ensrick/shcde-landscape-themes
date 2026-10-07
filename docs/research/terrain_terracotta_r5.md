# Shared soil terracotta hue R5 — 2026-10-07

State **PROPOSED**, preview only; game unchanged. Author finds R4 still sandy
and suggests a little orange or reddish soil from observed photographs. This
is an appearance exploration, not a claim that every Greek landscape is red.
No downloaded reference or source asset added.

Run `python tools/preview_terrain_terracotta_r5.py` after the preserved R4 fields
and registered RockyR3 rendered coverage passes exist. Outputs are ignored
`work/terrain_terracotta_r5/`, copied to Downloads/Byzantine Soil Terracotta R5.
Source/output hashes and numerical checks are in its manifest. Original grade
recipe by Astra (ChatGPT Codex); public original-art licensing remains undecided.
Reuses credited CC0 source art and the existing registered provenance gate.

## Recipe and preservation

Preserve R4 geometry1.25 scale,2/5/25/55/80 grass targets, source grass/stone
materials, lighting, sharpness and native512x256 dimensions. Apply one shared
soil-only RGB hue delta[16,-4,-7.46], weighted by the same rendered soil coverage
approximation used in R4. The blue coefficient cancels the weighted sRGB
luminance change. Limit all three delta components together at gamut edges;
round once. Do not filter, resize or sharpen the image again.

Solid grass/stone pixels and all alpha values remain exact. Mixed pixels change
in proportion to visible soil. This uses original3D alpha/holdout passes, not
hand-painted selections. It is a deterministic full-field finishing proposal,
not a replacement shader or a finished native tile/edge export.

All five preserved R4 field hashes and registered rendering inputs pass.
Maximum per-pixel luminance rounding error is less than0.51 on a0-255 scale.
Earth mean luminance remains about142.7; its fine-detail RMS remains11.90.
Exposed soil changes from roughlyRGB162/140/115 to178/136/107. This is a hue
change, not another exposure or contrast adjustment; perceived brightness
still needs the author's review.

Inspected the Earth/Rocky/Thin comparison at matching native pixel scale.
`earth_hue_comparison.png` compares current R4 on the left and proposed red-brown
on the right; `grass_hue_comparison.png` shows the same change under Thick/Oasis.
No install, game launch, object/tree/house edits or changed rock/marsh artwork.
Author subsequently said "That looks good" about this soil colour, then asked
to soften harsh grass shadows/dark spots. Treat the hue as liked direction,
not acceptance of the complete terrain. R6 review is documented in
terrain_shadow_r6.md; exporter integration and in-game acceptance remain pending.
L-17.
