# Animal R4 native facing and definition candidate

Author rejected installed0.2.1: every action appears sideways and indistinct.
Native sprite PPU is64, not the candidate's old100. Original sources are preserved.

107 pilot frames (all8 facings and complete right-facing Walk for deer/stag/fawn/
wolf/bear) are rendered and finished. Review:
Downloads/Byzantine Animal Facing Review R4/index.html.
`review.json` binds every raw and finished image to the same source/helper hashes.
Not installed or accepted. The paired native/failed/candidate comparison is at
game-relative scale; the failed row is reduced64/100, explicitly showing its
wrong facing and wrong size. The direction sheet is labelled1.35x nearest.

Sources/config/helpers: `inputs.json`. Native facing and PPU regression:
`tools/animal_visual_r4_check.py --baseline` fails handedness at facing1;
`--baseline --ppu-only` separately fails NATIVE_PPU;
the candidate passes14 checks. Actual source expressions/constructor literals
are checked; this is not a fake native/Unity playback certification.

The renderer executes only the hash-pinned setup_render/set_view/setup_lights/
Camera definitions from the exact Byzantine troop renderer. The finisher executes
the hash-pinned _blur_scalar/finish_body/shadow_coverage helpers.64 samples,
filter.75, Standard color, fixed camera and model turntable, area key/fill,
projected evaluated-mesh shadows and alpha-preserving interior sharpening.
Animals have no team tint; no team mask is invented. Original poses/models are
never saved or deformed. Source registration is checked before opening scenes.

Pilot A failed because Blender resolved a relative render output against the
drive root, and Blender returned0 despite the script exception. Preserve
work/animal_visual_r4/pilot_a/render.log and failed_wrong_output_path.png.
The single misplaced own image was copied/verified and removed from its unintended
temporary directory. Corrected B resolves input/output before opening scenes and
uses `--python-exit-code 17`; require the final bound manifest, not process exit
alone. B completed107/107 and all body alpha/bounds checks. This refusal is not
reported as a successful render.

Full bank rendering/packing, actual R4 runtime build/atlas verification and
author native-size appearance/game review are required before installation.
L-28 remains open.0.2.1 startup correction is retained and its actual live log
now records shell destruction, driver, placement and draw. Boar remains withheld.

2026-10-12 complete offline review replaces the pilot-only checkpoint above.
4504 frames/46 action banks/368 direction loops; native64PPU makes the sprites
1.5625 times installed size.7792 native keys/11 atlas pages roundtrip exactly.
Use Downloads/Byzantine Animal Review App/index.html (Corrected game sprites);
3D source previews remain available and all208 old files are protected.
Review controls: animal/action/facing,play/pause/step/speed,1x/2x/3x zoom,old
100PPU size comparison,notes/verdict/export with distinct source-bound storage.
No installation or visible/gameplay acceptance. Boar source remains in3D
review, with its native adapter still disabled. See verification.json and
tools/animal_visual_r4_app.py; complete native image and alpha receipts are
in Downloads/Byzantine Animal Facing Review R4 Complete/review.json.
