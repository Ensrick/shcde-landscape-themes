# Tree animation and woodcutting research

The current asset audit, native frame contract, source/licence records and work
queue are maintained in [art/trees/README.md](../../art/trees/README.md).

The 2026-10-02 audit covers the downloaded pine and Mediterranean cypress, four
visible growth sizes, native wind playback, felling/harvesting states, and the
runtime extension needed to add trees to the existing per-map theme framework.
It includes the distinction between native single-sequence falls and optional
multiple-direction felling. The `forest_r2` pass and runtime 0.2.0 implement the
theme-scoped tree package. Check `runtime/installed.json` for actual installation
and `runtime/out/tree-audit-*/result.txt` for runtime results; finished previews
alone do not establish deployment.
