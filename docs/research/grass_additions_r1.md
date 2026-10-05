# Sparse grass and groundcover additions — R1, 2026-10-04

State: PROPOSED, not installed. Request: "maybe add some of my grass and
groundcovers spread out on these ones too but make sure that grass color
matches perfectly". Candidate bases: lush sunsoaked Oasis R2 (`cff69c6`) and
unchanged approved Thin/Thick Scrub. Approved dry Earth R7 and tree lighting
candidates are untouched.

## Actual sources and geometry

- Supplied CC0 Grass Medium 01: mid_c and small_b LOD1 meshes.
- Supplied CC0 Grass Medium 02: a and b meshes.
- Supplied CC0 Leafy Grass diffuse/mask textures: one small flat masked patch.
  The Leafy Grass download has preview sphere/plane geometry, not individual
  foliage meshes. It is not represented as a supplied 3D groundcover model.
- Grass Path 2 was inventoried only and is not used or credited as an input.
  Source provenance for the three used assets is already in CREDITS.md.

Each tile gets four short mesh clumps, including a lower spreading clump, plus
one small irregular leaf patch. Continuous best-of-16 random roots separate
clumps without a grid. The patch is placed in a gap; its entire surface remains
flat. Clumps are uniformly scaled, translated and rotated about Z only. Native
ground is not bent, displaced, resized or repainted.

## Colour matching in the 3D materials

Sample each family's actual base pixels for shade/midtone/highlight colours.
Copy source materials and their shader groups; remap their albedo detail to
that palette while retaining geometry, normals, roughness and grass alpha.
Perform a calibration render and apply per-channel linear gains on the model's
colour ramps. Mesh grass and flat leaf patches are calibrated separately.

Leaf-mask range 0.08–0.45 makes the tiny supplied mask readable; fine leaves
remain translucent at native scale. Calibration uses alpha-weighted leaf pixels,
not a false assumption that groundcover always has opaque pixels. No finishing
pass recolours the rendered vegetation. Calibration is a repeatable match,
not proof that every differently shaded pixel has an identical colour.

## Checks and visual evidence

192 macro frames (64 per family), 768 mesh instances and 192 flat patches.
Added alpha-weighted coverage is about **2.02%** for each family. Grass-render
mean RGB differs from its family base by at most **4.58/255 per channel**;
the finisher checks max channel difference below 10. Source assets and base
pixels are hash-checked. Final size, pivot and alpha remain exactly native.
Blades stay within their source frame; the additions are composed inside the
original alpha footprint. All native base pixels beneath the layer are retained.

Both comparison sheets were inspected. The additions are deliberately subtle
against the already dense native grass. Field: base left/additions right. Detail:
enlarged native base/combined/original 4x Blender addition layer. No image
generation is used. These offline composites do not simulate runtime lighting.

```text
python tools/compose_grass_additions_r1.py --prepare
blender -b --factory-startup -P tools/preview_grass_additions_r1.py -- --calibrate --samples 24
python tools/compose_grass_additions_r1.py --calibrate
blender -b --factory-startup -P tools/preview_grass_additions_r1.py -- --samples 24
python tools/compose_grass_additions_r1.py
```

Ignored evidence: `work/grass_additions_r1/` contains source inventory, plan,
calibration, render recipe/input hashes, raw renders, 192 combined candidate
sprites, checks, `grass_additions_comparison.png`, `grass_additions_detail.png`.
Downloads review copies: `Byzantine Grass Additions R1`.

Native derivatives stay local. Pending: author colour/spacing review, remaining
88 frame offsets per family (singles and smaller macros), transitions, export
and installation from a committed package, and author acceptance in game.
