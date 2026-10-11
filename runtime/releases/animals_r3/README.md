# LandscapeAnimals0.2.1 — startup correction, private QA

Corrects0.2.0 losing its persistent driver when SHCDE destroys the plugin Unity
shell during startup. Static process-held ownership survives that event; cleanup
belongs to the independent driver on application quit or actual driver loss.
No native hook signatures, art, balance, placement policy or save schema changes.

Use the existing Landscape dropdown: Byzantine, then place **fresh** Gazelles,
Hyenas and Lions. Their placed bodies should be deer/stag, wolves and bears.
The placement ghost/editor button remains native. Desert placements and earlier
animals keep their own style. Camel/boar behavior remains unchanged/withheld.
The frozen0.2.0 README contains unchanged mappings, gameplay limits and provenance.

All7792 native keys/11atlases remain byte-identical. Config is preserved.
Only LandscapeAnimals DLL/info/README/AUDIT plus new CHANGELOG are installed;
LandscapeThemes and all other plugins are protected by the shared installer.

Build and lifecycle tests use committed exports via
`tools/diagnostics/install_animals_r3.py --game <game> [--install]`.
No game launch or desktop input. Version0.2.0 failure review remains at
`docs/engineering/L28_ANIMALS_020_FAILURE_REVIEW.md`.

Bounded logs distinguish ANIMALS_SUBSCRIBED, ANIMALS_LIBRARY_READY,
ANIMALS_SHELL_DESTROYED, ANIMALS_DRIVER_TICK, ANIMALS_WAIT,
ANIMALS_DRIVER_READY and existing ANIMALS_READY/PLACE/DRAW. Seeing READY alone
does not verify the requested output. Shutdown logs reason once. TraceFrames
remains disabled by default and its4096-tuple map cap is unchanged.

Author QA still OPEN: fresh placements, mixed desert/Greek animals after selector
switch, movement/rest/combat/death, save/reload and offspring. Do not close L-28
without live evidence and the author's verdict. First confirm the no-op is gone.
