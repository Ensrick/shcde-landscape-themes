# Legacy menu retirement R1 — LandscapeThemes0.4.2.1

Owned source: `tools/legacy_menu_retirement/`. See its reproduction/installation
commands and `docs/engineering/GREEK_DUPLICATE_SELECTOR_2026-10-17.md`.
This exact-baseline recipe preserves the existing ABI-adapted runtime instead
of rebuilding dirty historical sources. No binary or art duplicate is committed.

Input: `A944C7C400C04D14F1BD95138F29158351C27502E1C6A0BF187A7A4099C5D017`.
Output: `0A954BE0F417C9E438E571F26904268BB50AF3797E158344088AB17FA3E07557`.

The old Byzantine/Desert dropdown is retired; Framework owns the sole selector.
Old content render/save and animal bridge stay active. This does **not** finish
the Greek provider migration or fix the separately owned Framework freeze.
Source evidence is in `VERIFICATION.json`; deployment status must be read from
`INSTALLATION.json` once that file exists. Author acceptance remains open.
