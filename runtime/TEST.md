# Landscape themes 0.1.1 - test

Installed with the **real Byzantine art** for Earth, Earth and Stones, Scrub, Thick Scrub and Oasis
Grass (760 frames). Other ground (sand, beach, marsh, rocks, water, hills) stays stock.

1. Open the Map Editor with any map. A **Theme: Desert** button sits near the top left of the HUD.
2. Click it. It changes to **Theme: Byzantine**, and every Earth, Earth and Stones, Scrub, Thick Scrub
   and Oasis Grass tile shows the Byzantine ground. Click again: the stock ground comes back.
3. Set Byzantine, save the map, reopen it (and start it as a skirmish): it opens as Byzantine. A map
   never saved with Byzantine opens as Desert.

Log lines to look for in `BepInEx\LogOutput.log`: `Landscape themes`, `Theme 'byzantine' (real art)`,
`Theme OFF`, `Map Editor tab:`. Undo: `runtime\rollback.ps1`.
