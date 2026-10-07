# Oak fall R3 - PROPOSED, 2026-10-07

Author requests softer, more fluid motion and observes choppiness. R2 had only
8 frames in its review GIF. Preserve R1 and R2; this round changes fall only.
No complete sprite export or installation is approved by these requests.

## Review

- `felling_fluid_four_views.gif`: all four facings, 49 independently rendered
  samples of the saved 3D action, every half-pose. Alternating 30/40 ms GIF
  delays give about 29 fps and 1.68 s of movement, then a 1.1 s final hold.
- `felling_all_growth.gif`: all four growth stages at the same sampling/timing.
- `felling_native_eight_views.gif`: same motion sampled down to eight poses,
  with sample-spacing-aware holds and the same total duration. This exposes
  the native frame budget's remaining stepping; it is not a deployed atlas.
- `felling_before_after.gif`: R2/R3 eight-pose comparison. R2 source samples
  are retained; these comparison holds are illustrative, not measured game timing.

The mature/young/medium native fall currently has eight images, saplings six.
The 49-sample clip does NOT show what the unchanged native sequence can display.
Achieving this smoothness in-game requires more displayed poses, a measured
animation clock and a per-tree render route that preserves native lifecycle IDs.
That runtime work is still pending. Do not merely slow down eight held images
or label the high-frame review as installed/native frame-rate performance.

## Motion change

Shape-preserving cubic Hermite profiles reduce abrupt speed changes without
overshooting the specified angles. The saved action is sampled at 25 keyed poses;
the review evaluates its actual between-key shapes and trunk motion at half poses.
Branches still use Jagobo's human-authored donor wind displacement, reoriented
into compression/recoil. Peak compression falls from 1 to 0.72 of that field;
recoil from 0.85 to 0.44. Trunk peak/rebound changes from 83.5/79.2 degrees to
83/80.6 degrees. Recoil takes three pose intervals rather than two, and its
secondary settle is gentler. Original final angle remains 82 degrees.

Local diagnostic: maximum sampled trunk acceleration falls from 6.8333 to
2.5634 degrees/pose squared. This measures only this curve, not physical realism
or author acceptance. The field is authored motion, not a calibrated simulation.

The original endpoint contact coefficient and key are retained exactly; all added
residual keys return to zero. The rooted stump, standing/wind/growth, harvest,
logs, materials, maps, lighting and cameras are protected.

## Evidence and reproducibility

Read `checks.json`, `manifest.json`, `render_metadata.json`, `review.json`,
`motion_comparison.json` and `final_render_checks.json`; `files.json` pins review
and recipe bytes. Independent reopened checks cover 97 quarter-pose samples,
all four ages, ground contact, finite vertices/topology, unchanged unrelated
geometry/appearance and exact settled world geometry/corner normals against R1.
Rendered endpoints are also compared against the reviewed R2 frames using the
same native cameras. Visual review remains the author's decision.

The first private 25-pose review render is preserved as a local audition with
`render_metadata_25pose_trial.json`; it was replaced by the denser review to
address the frame-count feedback. No rejected scene/clip was silently deleted.

Run Blender5.2 headlessly, two threads, Python errors fatal:

```powershell
blender -b -t 2 --python-exit-code 1 --python tools/spring_kermes_oak_r3.py
blender -b -t 2 --python-exit-code 1 --python tools/check_kermes_oak_spring_r3.py
blender -b -t 2 --python-exit-code 1 --python tools/render_kermes_oak_spring_r3.py
python tools/preview_kermes_oak_spring_r3.py
```

Builder refuses to overwrite `work/kermes_oak_r3/lifecycle.blend`. Verified R1
source inputs and unchanged source intake are required. R3 starts from R1 to
preserve the same protected endpoint and unrelated art, not from a lossy GIF.
All review sheets use Cycles with unchanged sprite lighting/materials, 16 samples,
no denoising, original pixel density and rooted crops without resampling.

Source: Jagobo, Animated Oak Trees, CC BY4.0; exact model URL, original source/map
hashes and licence evidence remain in CREDITS and the R1 intake/registry.
Additional modification notice: reduced contact/recoil and eased fall profiles;
no new third-party input. Public licensing of original project recipes/art
remains an owner decision. Source archives are not shipped.

## Next

Author reviews softness, motion and frame-budget comparison. After approval,
freeze the selected scene, resolve in-game frame/timing support, render the
required full package and verify IDs/pivots/harvest transitions before installation.
The staged R1 package is historical art, not the current corrected candidate.
Installed LandscapeThemes0.2.7 remains unchanged.
