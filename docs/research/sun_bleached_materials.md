# Sun-bleached landscape treatment

Research: 2026-10-03. **Proposed follow-up only; not part of the approved R7 install.**
The author requested a little research while the reviewed art was exported for
an actual in-game preview. Review that installation before adding another look.

## Useful published approach

Adobe's Sun Bleach generator uses world-space normals and ambient occlusion,
with an optional mask and controls for coverage/contrast. This provides a useful
precedent for fading exposed areas selectively rather than applying the same
white tint everywhere. [Adobe: Sun Bleach](https://experienceleague.adobe.com/en/docs/substance-3d-designer/using/substance-graphs/nodes-reference-for-substance-graphs/node-library/mesh-based-generators/mask-generators/sun-bleach)

Base colour, roughness and illumination should be treated separately. Adobe's
PBR guide keeps lighting out of base colour apart from limited micro-occlusion;
it explains that roughness spreads reflections into broader, dimmer highlights.
Thus brighter light and a pale material are different adjustments. The guide's
base-colour ranges concern material inputs, not the final lit sprite pixels.
[Adobe: PBR Guide, Part 2](https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2)

## Proposed adaptation for this project

These are art-direction hypotheses to test, **not measured local weathering or a
proven SHCDE recipe**:

- Dry grass: keep a muted straw hue, soften excessive yellow saturation, lift
  exposed blades, and retain dark gaps. Distinguishable clumps matter more than
  globally pale pixels. The installed R7 candidate already tests lower saturation
  and higher contrast at the reviewed average brightness.
- Rock/earth: try a small warm-grey/chalk-coloured shift in exposed upper values.
  Keep crevices readable. Do not push everything toward pure white or recolour
  all shadows yellow. First assess the already approved brighter rough ground.
- Pines/cypresses: keep their recognisable green and the bright leaf glints.
  Avoid applying a dry-grass treatment indiscriminately to the living foliage.
  A restrained fade on exposed bark/wood is a more useful first weathering test;
  canopy highlights can continue to come from the actual light rig.

### Where we own the 3D source

Prototype an exposure mask using surface orientation and occlusion, with a small
amount of stable position variation. Blend a restrained pale material colour
through that mask; adjust roughness independently. Keep the same R7 illumination
for comparison so a material change can be judged on its own.

**Bake or store the mask in the undeformed/rest geometry or UV space.** A weathered
patch must move with its surface. Recomputing weathering from animated world
normals/AO would make leaves change colour as they sway, and a falling trunk
would acquire a different bleach pattern. It is appropriate for current lighting
to change as the trunk falls; accumulated surface weathering should stay fixed.

### Where we only have native sprites

There is no reliable normal/occlusion information in an already lit sprite. Use
a conservative colour/luminance curve across each complete frame family; do not
claim this recovers physical exposure. Preserve source alpha, dimensions, pivots
and atlas UVs. Use a single fixed recipe per family, not per-frame auto-contrast
or normalization, which could produce wind/felling flicker.

## Small next experiment

After in-game feedback, compare the installed baseline with one mild candidate:
one dry-grass patch, one rough-ground patch and one pine. Show both at game pixel
scale on the same background, including a reverse tree view and a fallen state.
Check canopy depth, readable grass clumps, intact shadows, highlight clipping and
terrain joins. Keep Oasis green distinct. Only propagate an approved result to
all angles, growth stages and lifecycle frames.

No extra sun-bleach effect has been silently added to the R7 package. Its exact
grass/lighting recipes are in `art/terrain/review/contrast_r7/`, and its rough
ground/olive brightness recipes are in `art/terrain/review/tone_r6/`.
