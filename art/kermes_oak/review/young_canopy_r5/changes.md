# Young oak development R5 — PROPOSED

Author,2026-10-08: “reduce the leaves on the younger variants”, then
“Instead of just scaling them down can you reduce things that are signs
of growth like extra branches”. R4 standing wind and slower-gust review are
the preceding candidates; the installed R3 lifecycle remains preserved.

## Development rather than another scale reduction

Recover branch ownership from the registered Jagobo GLB's actual first oak
skeleton and skin weights in a separate source import. Confirm source evaluated
vertex order, neutral coordinates and polygon topology against every R4 age
before selecting anything. No armature conversion, new leaf texture or arbitrary
per-triangle visibility painting is used.

Use nested removal sets, with complete descendants:

| Stage | Branch roots absent | Intent |
|---|---|---|
| Medium | bone3, bone823, bone637 | Lose a few secondary lateral branches |
| Young | bone2, bone821, bone637 | Main leader retained, fewer large branch families |
| Sapling | Young set plus bone671 | Simplest crown and least developed branching |
| Mature | None | Preserve full mature tree |

These opaque source bone names are pinned to this GLB, not universal tree labels.
Record them with their descendant names and source hashes in the manifest.
All three younger stages retain their existing height and width; no additional
scaling is performed. Retain or remove entire connected leaf cards according
to their branch family, reconnecting glTF seams only for identification.
Do not weld or modify the source art's UV/normal seams.

Apply the same selector to younger standing, falling and remaining harvested
geometry using nearest neutral-source vertices. Root/cut-cap stem geometry
stays present. Put visibility selection on separate copied mesh data; keep
underlying shapes, UVs, material networks, packed textures, wind curves and
fall/contact actions unchanged. Clear orphaned glTF weights at the new selector
index before assignment. Mature and withered mature geometry have no selector.

## Gates and review

Reopen the saved scene; compare protected appearance/raw geometry/actions;
inspect finite, above-ground evaluated geometry through49 fractional poses.
Check standing selector output against the exact retained wind vertices.
Review all four ages/four map rotations with the existing production Cycles
camera and lights. Compare all100 mature full-scene alpha/pivots and isolated mature RGBA
sprites against R4 (exact full-scene alpha/pivots; bounded final-byte rounding
only for isolated RGB/alpha). See preservation_review.md for the
initial full-scene RGB gate failure and its controlled reproducer. The normal GIF uses100 ms review steps; gust uses the proposed140 ms.
GIF timing remains illustrative, with native timing integration still pending.

Reproduce with headless Blender5.2 (`--background --disable-autoexec
--python-exit-code 1 -t 2`), from the repository root:

1. `--python tools/thin_young_oak_r5.py -- build`
2. `--python tools/thin_young_oak_r5.py -- check`; stop on failure.
3. `--python tools/render_young_oak_r5.py`
4. `--python tools/check_young_oak_mature_r5.py`; isolate mature for matched comparison.
5. Bundled Python `tools/preview_young_oak_r5.py`.

Do not overwrite an existing R5 scene to retry: preserve the failed candidate
first. Recipes are registered before input use, and source/provenance gates
run before importing the GLB. Historical R4 and installed art remain unchanged.

Author review, young fall/contact appearance, native export and actual game
timing/placement/growth/harvest acceptance remain open. The other two source
tree shapes still require complete independent lifecycle banks (L-26). No
production export, runtime change or install is implied by this preview.
