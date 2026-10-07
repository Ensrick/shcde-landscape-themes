# Landscape repair 0.4.1 — diagnostic deployment authorized, acceptance pending

Installed 2026-10-07 from `2411252236727187d2810a9121408e49bf52947f`;
receipt `../../out/landscape-repair-r4-installed.json`. All nine committed-export
suites and 22 native-cell cases passed their expected outcomes. Only DLL/info
changed; 2,812 art/data files retained exactly. No game launch; L-18 remains open.

Read `../../../docs/engineering/L18_040_FAILURE_REVIEW.md` before use. Baseline:
R3 / a5d32c987b2bc637f8c26225c7e0023e188d791b. Frozen R3 remains unchanged.

This candidate waits for stock sprite readiness, rejects incomplete macro
packages, validates all atlas rectangles, clears failed private art transactions,
and adds bounded stage/placement/resolve/persistence logging. All art remains the
installed R3 art; no assets, source GM arrays or gameplay logic are modified.

Build: `dotnet build LandscapeThemes.csproj -c Release -p:GameDir=<game-dir>`.
Run the regression runner from the repo root. The author requested installation
on 2026-10-07: “Ok, get it installed and try to fix”. Use the committed-export
installer `tools/diagnostics/install_landscape_repair.py --game <game-dir> --install`.
It requires the exact frozen 0.4.0 baseline, runs source regressions and native
cell tests, changes only DLL/info, backs up both and writes a distinct receipt.
Partial startup rollback, native/managed integration, building refresh ordering,
performance and the live acceptance matrix remain unresolved. This is the
author-authorized diagnostic correction of the reproduced loading failure, not
acceptance of the complete landscape feature or a general distribution release.
Read the eventual installation receipt; do not infer installation from this file.
