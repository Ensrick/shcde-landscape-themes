# R1 full-review invocation failure — 2026-10-09

Scope: private offline render invocation; no scene, sprite, runtime or game write.
All animal issues remain open. Single-agent review, not an independent audit.

Observed RED: the first full-review command omitted Blender's `--` separator.
The frozen renderer's argument parser failed with `ValueError: '--' is not in
list` before loading any candidate or creating a render bank. Exact evidence
is retained at `work/animal_death_effects_r1/full_invocation_failed.log`.
This is a command-construction error, not a failed animation/attachment check.

Correction: rerun the unchanged frozen recipe with explicit
`-- --animals wolf deer stag bear boar`, preserving the failed log first.
The completed full-review manifests/receipt establish the corrected command
result. No recipe change, overwrite of failed art, or relaxed gate.

Reproduction rule: Blender script options always follow `--`, even when a
renderer has defaults. The R1 guide now spells out that exact full command.
Complete source preservation, floor/crop/view/frame checks and author review
remain separate; a successful invocation is not art or in-game acceptance.
