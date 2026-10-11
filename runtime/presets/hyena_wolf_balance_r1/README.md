# Hyena/wolf mod baseline — author2026-10-11

**PROPOSED / recorded balance preset, not a loaded runtime feature.**

Author: "Then I consider that a bug. Hyenas should be5000 and50, and we'll
make wolves identical in that regard as well." Clarification: "Part of our
mod will be nerfing those hyenas to be weaker than lions."

Current baseline in [balance.json](balance.json): both hyenas and wolves have
5,000 maximum health and50 normal melee damage. This supersedes any earlier
suggestion that native hyenas stay at12,000/100 while only cosmetic Greek wolves
receive weaker stats. The nerf applies to hyenas through the Byzantine mod;
ordinary lion stats remain intact. It is not a change to the vanilla game or
the independent Unit Stat Editor's source/default generation.

The exact native lion/hyena12,000/100 and SH1 wolf5,000/50 observations remain
historical baseline evidence; do not rewrite NATIVE_CONTRACT.json to claim those
source values changed. Both numbers are native engine values, not UI health or
damage per visible swing. Wolves retain the separately requested SH1 behavior
and other stats. The two-number hyena nerf does not by itself change movement,
incoming projectile resistance, AI, or unrelated special matchup entries.

Integration requirements before promotion: apply the baseline through owned
wildlife runtime, respect explicit Tweaker configurations, preserve native
lion/camel/other animal defaults, handle existing and newly spawned hyenas
without healing loaded animals, and expose effective values in bounded logs.
Do not use the editor's current placement palette to decide whether an existing
hyena gets the nerf. Pure data alone cannot establish any of these behaviors.

Track with L-28-HYENA and L-28-AI. No game config files, assemblies, dependencies
or approved animal art were modified when recording this preset.
