# LandscapeThemes shared tile refresh: recorded Codex source candidate (2026-12-02)

Recorded 2026-12-03 by Claude (byz-issues agent) at the lead's request; source only, not built,
tested, installed or published. The four files here are copies of Codex's packet (stored with LF line endings by this repo's text attributes; the original files use CRLF)
`D:/CodexOwnedWork/2026-12-02/landscape-tile-refresh-consumer-source-1/` (CANDIDATE.diff SHA-256
`08b5ee4bd56faa8a70f379b95bf00853f30dfb6cf9456776c0b8460dcce630bf`), kept here because that folder is
machine-local working storage.

- What: `CANDIDATE.diff` changes six paths under `runtime/legacy_compat` at base `7a16019`: an optional
  `SharedTileRefresh` adapter that registers LandscapeThemes' tile redraw with APIShared's public
  tile-refresh contract instead of its private D90D0 hook, with the private path kept when the feature is
  absent (README.md, API_FEATURE_BINDING.json).
- Blocked on: an APIShared release that includes #167 (the binding pins develop `4a56669b`). Installed
  APIShared is 0.73.4; the staged cohort is 0.84.0.
- Next step after that release: apply the diff on the then-current `runtime/legacy_compat`, give it a new
  LandscapeThemes version (the installed build is 0.4.2.2, `f9dcf1dd`), build from the commit, AbiCheck,
  ParityGate and the guarded install, then author acceptance of tile and tree drawing.
