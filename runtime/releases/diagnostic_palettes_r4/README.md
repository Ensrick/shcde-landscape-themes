# Diagnostic landscape candidate 0.4.1 — PROPOSED, not installed

Read `../../../docs/engineering/L18_040_FAILURE_REVIEW.md` before use. Baseline:
R3 / a5d32c987b2bc637f8c26225c7e0023e188d791b. Frozen R3 remains unchanged.

This candidate waits for stock sprite readiness, rejects incomplete macro
packages, validates all atlas rectangles, clears failed private art transactions,
and adds bounded stage/placement/resolve/persistence logging. All art remains the
installed R3 art; no assets, source GM arrays or gameplay logic are modified.

Build: `dotnet build LandscapeThemes.csproj -c Release -p:GameDir=<game-dir>`.
Run the regression runner from the repo root. No installer is provided here.
Partial startup rollback, native/managed integration, building refresh ordering,
performance and the live acceptance matrix remain unresolved. Do not install or
call this game-ready merely because the build and loader regressions pass.
