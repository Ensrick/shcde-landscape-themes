# LandscapeAnimals 0.2.3.1

Compatibility release of 0.2.3 for Script Extender 2.14.4 (installed) and 2.14.6 (next official).
Same art, sizes, tone, placements, save data and gameplay as 0.2.3; boar stays disabled.

- Source: `src/` is `animals_r5/src` with the version string changed, plus
  `src/AnimalDependencies.cs` (reviewed Extender builds). The shared record/placement code still
  comes from `animals_r2/src`.
- Review of the Extender members the plugin uses: [SE_REVIEW.md](SE_REVIEW.md).
- Art: the installer copies `animals_r5/animals` unchanged and verifies every file against the
  installed 0.2.3 hashes.
- Guarded installer: `tools/diagnostics/install_animals_r5_se2144.py --game <game> [--install]`
  (game closed, install lock, AbiCheck, rollback copy, receipt in `INSTALLATION.json`).

INSTALLED does not mean author visual acceptance; L-28/C-LAND-03 stay OPEN.
