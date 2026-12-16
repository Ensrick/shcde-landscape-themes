# Landscape themes — installed 0.2.6

0.2.6 adds seven Byzantine houses (112 tiles) plus 0.2.5's slope tops,
raised-terrain sides and cliff-32 placeholder fix.
It is installed with all 3,248 resource hashes checked. The windowless managed
Art audit PASSED (`out/tree-audit-20261003-235435/result.txt`, exit 0), including
112 house pieces, 2,404 selected terrain entries, 2,820 reversible mappings and
unchanged global sprites/unrelated buildings.
Review houses, slopes/cliffs in all map orientations and toggle Desert/back.
The earlier audit evidence below is historical for 0.2.4.

Current installation and exact test evidence: [READINESS.md](READINESS.md).
Reviewed R7 grass/tree lighting, R6 rough-ground brightness and lighter olives
are installed. The previous 0.2.4 managed Art audit passed:
`out/tree-audit-20261003-213431/result.txt`, exit code 0. See READINESS.md for
its scope; the older native tree-packet fixture failure remains separate.
The current terrain-specific review list is in READINESS.md.

## In-game checklist

0. On a Byzantine map, place several hovels to see all seven designs. Review
   roof seams, scale, adjacent buildings and units passing in front/behind. Toggle
   Desert/back; existing houses must restore/reapply. Native build/fire/ruins
   overlays remain native in this first house-art pass.

1. Open an editor map. Set **Theme: Byzantine** using the existing theme button.
   The two palm types become pines/cypresses. Place a patch of each palm type to see
   all three shapes. The placement ghost is representative; the shape at each
   placed position is chosen deterministically. Olives are about 15% brighter
   than 0.2.3, while still darker than native. Other vegetation is unchanged.
   R7 retains the 30% larger R3 pines in all growth stages. Both tree families
   should have brighter lighting and stronger foliage contrast; sizes, materials
   and animations match R3. The author already confirmed R3 drew interactively.
2. Watch normal wind and faster gusts. There should be noticeably more crown sway
   than the earlier preview, without the root sliding.
3. Rotate the map through all four directions. Each tree should remain the same
   shape and rooted in the same place, with its corresponding rendered view.
4. Switch to Desert and back. Original palms should return immediately in Desert;
   the same pine/cypress shapes return in Byzantine.
5. In a playable map, let woodcutters fell both kinds from different approaches and
   harvest them completely. Check fall contact, stump alignment, progressive
   shortened logs and overlap with workers. No lifecycle frame should be a palm.
6. Save/reopen a Byzantine map and play it as a skirmish. Trees and ground should
   retain the theme. An unrelated Desert map should still show native palms.

## Headless technical check

With SHCDE closed and Steam already running:

```powershell
./runtime/install.ps1 -Art real
./runtime/test-trees-headless.ps1 -Scope Art
# Separate native map regression:
./runtime/test-trees-headless.ps1 -Scope Theme
```

It directly launches Unity batch mode, never Steam `-applaunch`, and never opens
an interactive game window. A temporary development `steam_appid.txt` prevents
Steam relaunch; only the file created by this invocation is removed. Existing
games and files are preserved. The test owns only its own process, creates a
disposable editor map, writes a new review map only inside its workspace output
folder, reloads that test map, and quits on completion. It never saves over an
existing map. The earlier 0.2.0 audit did not save a map.

`runtime/out/tree-audit-*/result.txt` records PASS/FAIL. Checks: all 3,552 assets,
native vegetation placements, six visible shapes, all four map rotations, stable
shape identities, every 148-frame native lifecycle index through both draw hooks,
transparency, theme reversal, and unchanged native GM sprites. `-Scope Theme`
also checks map save/reload, fresh maps, a read-only stock map lacking metadata,
explicit Desert maps, native map-to-play and save-file loader entry points.
It checks renderer ground caches in editor mode; it does not play full skirmish
battles. The save-file entry-point test uses the generated map fixtures, not a
completed player save-game roundtrip.

`-Scope Trees` instead runs the prepared native axe/fall/resource-depletion and
juvenile-growth probe after save/reload. Those native simulation checks remain
**unrun** and separate from the passing sprite-routing and theme checks.
Native damage/resource calls do not test actual workers' pathfinding and overlap.

`runtime/installed.json` records the deployed version, file hashes and the previous
plugin backup. `runtime/install.ps1 -Art real` never launches the game. Logs:
`TREE_ART_READY`, `TREE_THEME`, `TREE_AUDIT` in BepInEx/Unity logs.

Plain materials preserve source colours; native foliage palette conversion is
not enabled. No baked ground-shadow layer is added, matching extracted native
tree sprites. Source/licence records: [tree README](../art/trees/README.md).
