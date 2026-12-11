# Foliage material comparison — 2026-10-02

User feedback: installed trees are dark and desaturated; add restrained leaf
sheen. This is a material preview, not a deployed full animation replacement.

`comparison.png` places two unretouched Blender renders for each representative
species side by side, at the export's native pixel scale. Geometry, pose, camera,
lighting and bark remain identical. The comparison background is only a layout.

Reproduce with headless Blender 4.4 `art/trees/preview_foliage_materials.py`, then
ordinary Python/Pillow `art/trees/compose_foliage_comparison.py`. The small render
uses two CPU threads to avoid occupying the GPU used by other chats. All six
approved `forest_r2` source scenes remain unchanged. The latest inspected source
hashes and original material values are in `material_report.json`; complete scene
provenance remains in each `candidates/forest_r2/<tree>/manifest.json`.

Candidate leaf material: after the existing colour graph, HSV saturation 1.3,
linear value 1.5; textured roughness remapped to 0.30–0.55, specular IOR level
0.45, coat weight 0.08 / roughness 0.4, subsurface weight 0.05. These are Blender
material settings, not a post-painted sprite mask or Unity tint. Alpha and
normal maps stay connected. A legacy Weight socket is only changed when present.

Additional user feedback: **pines are too small**. Run the Blender preview with
`--tree pine02 --pine-scales` for current scale, 20% larger and 30% larger, using
the same revised foliage material in all three. Scaling uses the model's
`mature_ROOT_GROUND` parent, never a resized bitmap; camera, pixel scale and ground
anchor remain fixed. The composer produces `pine_scale_comparison.png`. These
were size options for review. The author approved **30% larger on 2026-10-03**.
Carry that scale consistently into all three pine shapes, four ages, views and
fall/harvest states. Cypress scale is unchanged. The full export is `forest_r3`;
check the runtime installation record for actual deployment.

Before deployment, apply the agreed settings to all six scenes in a new round,
rerender every affected standing/fall/harvest frame and all views, rerun packing
and source-hash checks, and package/install with SHCDE closed. Do not mix newly
shaded wind frames with the old fall/harvest frames. Do not claim the material
revision is visible in-game until that full package is installed.
