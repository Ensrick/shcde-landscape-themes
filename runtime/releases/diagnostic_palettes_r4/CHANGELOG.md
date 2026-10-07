# Candidate history

## 0.4.1 (2026-10-07) — PROPOSED diagnostics, not installed

- Reproduce and isolate failed 0.4.0 terrain initialization.
- Wait for sprite-loader readiness before native sprite lookups; do not turn
  transient boot readiness into permanent art failure.
- Require complete macro coverage; validate every packed rectangle width/height.
- Release private generated art and clear mappings if ground/building load fails.
- Report hooks installed separately from art loading and actual placement/render
  counters. Log bounded aggregate metadata/lifecycle evidence.
- Open L-18 stays open. Live verification, startup rollback, cache/event ordering
  and performance gates remain pending. No art changed or game launched.
