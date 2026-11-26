# LandscapeAnimals changelog

## 0.2.3.1 (2026-11-26)

- Run on the installed Script Extender 2.14.4 and the next official 2.14.6. 0.2.3 refused both
  (`ANIMALS_REFUSED unreviewed SE binary`) and kept the native animals. The exact-binary guard
  now admits 2.14.1, 2.14.4 and 2.14.6 after a source review of every Extender member the plugin
  uses ([SE_REVIEW.md](SE_REVIEW.md)). Unlisted builds are still refused.
- Include Sol's committed polling change (04e99a7): the half-second deadline now runs before
  palette reflection, and the fixed default table is enumerated directly. It was tested offline
  and had not been installed.
- Art, frame tables, pivots, sizes, tone, placements, save data and boar status are unchanged
  from 0.2.3; the installer copies the 0.2.3 art bytes and checks them.

## 0.2.3 (2026-10-13)

Reduce displayed animal size20% from0.2.2 via80PPU, retain R4 direction repair.
Give all11 atlases a mild10% saturation/6% fixed-pivot contrast lift. Preserve
alpha/shadows, frame metadata, approved source scenes and all gameplay.
