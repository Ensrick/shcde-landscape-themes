# L-28 render-recipe byte mismatch —2026-10-08

Issue L-28 remains **open**. This is a candidate provenance failure, not an
installed-game failure. No game files were changed. Failed candidate commit
`f3901c790b` remains in history; original rendered helper bytes and preview receipt
remain in ignored `work/animals_r1/` and the historical commit's receipt.

The clean committed-source check found only `tools/render_animal_deaths_r2.py`
disagreed with its registered hash. Python `Path.write_text()` on Windows wrote
CRLF when deriving the helper. It rendered with SHA256 `e44fc4a2541b259c618d2d328dc251bdbced77bd1ec3f44a1bfee4c0e96f6c27`.
The row-owned commit tool intentionally normalizes whole-file CRLF to LF, so the
actual committed recipe was SHA256 `15eacd7e57c72408a3d7a5090eb53aa034531cbd0ed902c4e931da6312bb591e`.
The registry/receipt still identified the rendered CRLF bytes. On a clean clone,
the existing provenance preflight would reject that recipe.

Fix: normalize the working recipe to the committed LF form; update its unique
registry record's hash/byte count; replay the entire death render with that
registered recipe, then regenerate and compare the review's output hashes.
Meshes, rigs, local keys, camera/materials and world-root correction formula are
unchanged. Do not simply rewrite the historical receipt to pretend another input
was used. Replay outcome is recorded separately in
`art/animals/review/death_ground_r2/lf_replay.json`.

The replay verifies identical normalized recipe bytes/AST and all72 contact
samples/species maximum lifts. Its actual GPU-render output hashes differ from
the earlier preview. Pixel-perfect rebake reproducibility is **not established**;
no exact-pixel claim is made. The newly generated receipt records the actual LF
input and actual outputs. Original helper/receipt history is retained. Freeze
approved output files separately from source rebake recipes; preserve media
before replaying, not only hashes, so future pixel differences can be quantified.

Regression: `tests/animals_r1/test_committed_provenance.py <commit>` reads source
and registry **from Git blobs** and validates all six animal recipes plus the
three locally preserved originals. It must fail on `f3901c790b` and pass on the
corrected commit. The LF `.gitattributes` rules keep future clones consistent.
Use `write_bytes()` or explicit `newline='\n'` for byte-pinned source generation;
verify the committed export as well as the working tree before calling a render
reproducible. This repair does not approve animation quality or close native
frame/age/birth/shadow routing and in-game QA.
