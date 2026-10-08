# Retained animals audit — 2026-10-08

Read-only inspection of the installed Crusader DE and Stronghold 1 DE root
Unity `.assets` files. No game launch, deployment or animal overrides.

| Animal | Crusader DE findings | Stronghold 1 DE findings |
|---|---|---|
| Wolf | `body_wolf`: 1,440 named sprites, including 1,056 unsuffixed and 384 `x` sprites. Six sampled frames show actual wolves, distinct from the separate hyena bank. | `body_wolf`: 1,440; comparable wolf artwork, different atlas rectangles/poses. No claim of byte-identical banks. |
| Deer | `body_deer`: 2,696 named sprites, but sampled graphics are gazelles. No separate antlered-deer bank found. | `body_deer`: 2,696; samples show antlered deer. |
| Wild bear | No `body_bear` sprite bank found among 135,355 sprites in the root asset containers. `anim_dancing_bear`: 55 exists, but is a different asset. | `body_bear`: 632 named sprites. Samples include walking and rearing bear poses. |

The relevant animal samples reside in `resources.assets`, referencing
`body5Sprites`; Crusader's separate `body_hyena` has 1,200 sprites and uses
`body15Sprites`. The decompiled Crusader `spriteLoader.cs` registers
`body_wolf` as GM_BODY_WOLF, `body_deer` as GM_BODY_DEER, and
`anim_dancing_bear`; it does not register a wild-bear bank.

Reproducible audit: `tools/audit_retained_animals_r1.py --crusader-data <Crusader DE data directory> --stronghold-data <Stronghold 1 DE data directory>`.
Evidence in ignored `work/native_animals_r1/inventory.json` records container
SHA-256 hashes, sprite names, path IDs and owning containers for both installs. Local comparison
`animals_composited_comparison.png` samples indices 0,32,64,96,128,160.
Alpha-composite onto a solid background before viewing: near-transparent atlas
RGB can look like unrelated opaque sprite fragments in a transparent image
viewer. Two independent BC7 decoders reproduced the pixels; the solid-background
comparison resolved this apparent corruption. Do not repaint/delete those
transparent pixels as an alleged extraction repair.

Scope: names and sampled artwork in installed root Unity asset containers,
plus the game's sprite registration code. This is not a proof that no unnamed
bear/deer pixels exist in any possible bundle, and does not establish unused
simulation support. The installed Stronghold 1 DE supplies all three sprite
banks for a future explicit import investigation.

Native sprites are Firefly's proprietary game assets. Extracted previews and
atlases remain local/ignored; no distribution permission is inferred. There are
no new downloaded third-party animal models or textures in this audit.
