# Frozen ground R1 runtime (0.2.7)

This self-contained source snapshot is the source of the ground R1 installation.
The shared canonical runtime contains historical uncommitted work, so it was
preserved. `baseline_sources.json` records every inherited file's original hash;
only TerrainArt, TileSwap, the optional terrain audit and version declarations
change here. Future maintainers should integrate these small deltas before
retiring the snapshot; do not use the old canonical installer to overwrite it.

Run `tools/install_ground_tiles_r1.ps1` from the repository root. It exports this
snapshot from HEAD, builds that committed source, validates the frozen art and
preserves the installed object packages. The generated live receipt is
`runtime/out/ground-r1-installed.json`; it supersedes the historical canonical
`runtime/installed.json` for this deployment. Use the same script with `-Rollback`
to restore the previous plugin. Neither command launches the game.
