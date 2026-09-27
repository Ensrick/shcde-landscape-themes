# Landscape themes 0.1.0 - test

Installed with **debug art**: flat coloured diamonds with the frame number on them, only for
Earth, Earth and Stones, Scrub, Thick Scrub and Oasis Grass. Real art replaces them on a later install.

1. Open the Map Editor with any map. A **Theme: Desert** button sits near the top left of the HUD.
2. Click it. It changes to **Theme: Byzantine**, and every Earth, Earth and Stones, Scrub, Thick Scrub
   and Oasis Grass tile turns into a coloured diamond with a number. Sand, beach, marsh, rocks, water
   and hills stay stock. Click again: the stock ground comes back.
3. Set Byzantine, save the map, reopen it (and start it as a skirmish): it opens as Byzantine. A map
   never saved with Byzantine opens as Desert.

Log lines to look for in `BepInEx\LogOutput.log`: `Landscape themes`, `Theme 'byzantine'`, `Theme OFF`,
`Map Editor tab:`. Undo: `runtime\rollback.ps1`.
