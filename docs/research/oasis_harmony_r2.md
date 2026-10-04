# Lush sunsoaked Oasis — R2, 2026-10-04

State: PROPOSED, not installed. R1 Oasis colour was rejected: "The proposed one
is too desaturated, bright green lush, but sunsoaked." This correction does not
alter the separate tree brightness candidates or approved sparse dry Earth.

Rebuild all 152 Oasis frames from the original local SH1 DE green-grass pixels,
not from the desaturated R1 derivative. Chroma is multiplied by 1.05, with a
small luma-neutral green tint restricted to foliage. Warm RGB [12,8,1] light is
added according to existing brightness: smoothstep(clamp((Y-90)/80)). Darker
leaves retain depth; bright tips receive a sunlit warm lift. No blur, resampling,
perspective alteration or ground geometry changes.

Mean opaque luma rises from 100.012 to 101.126, **1.11%**. Mean distance from
the grey luma axis rises **12.0%** instead of reducing colour. Every source RGBA
hash and every output alpha is checked. Source rects and pivots remain unchanged.
The comparison was visually inspected; author acceptance is pending.

```text
python tools/preview_oasis_harmony_r2.py
```

Ignored output/evidence: `work/oasis_harmony_r2/`, including all 152 candidate
PNGs, `recipe.json` with source/output hashes, and `oasis_sunsoaked_comparison.png`.
Top row: original / rejected R1 / proposed R2. Bottom: unchanged Thin and Thick
Scrub. Review copy: Downloads `Byzantine Oasis Sunsoaked R2`.

These are local native-pixel derivatives, not distributable game assets. Game
lighting is not simulated. Latest additional request: spread some supplied 3D
grass/groundcover onto these grass families with matched colours; that is a
separate additive preview, preserving this base-colour candidate.
