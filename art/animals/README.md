# Greek animals: deer, stag and grey wolf

Status **PROPOSED**, 2026-10-08. No animal art or runtime has been installed.
User: "we should use the deer, stag, and wolf models and animations" and
"get started on the wiring up the wolf and deer as replacements when set to
byzantine landscape". Pig-to-boar and additional animals are later scope.

The existing landscape selector is **next placement only**. This is not a
map-wide replacement: newly placed Greek gazelles will display deer/stags;
newly placed Greek hyenas will provisionally display wolves. Desert animals,
previous placements, dogs/war dogs, lions and other carriers remain native.
Wolf-to-hyena is a provisional choice; the optional author question remains
pending. No Stronghold1DE animal art is used.

## Source and reproduction

Quaternius's [Ultimate Animated Animal Pack](https://quaternius.com/packs/ultimateanimatedanimals.html),
CC0-1.0, verified on the primary author page2026-10-08. Source receipt:
`../../docs/assets/animals_quaternius_intake_r1.json`; exact file hashes and
registered helper hashes: `../../docs/assets/landscape_assets.json`.
Original FBX files live in ignored `assets_src/animals_quaternius/`.
Their embedded materials are flat colour; no external texture maps were supplied.
Credits preceded import. Do not infer any licence for other Downloads files.

Use headless Blender5.2, `--background --disable-autoexec --python-exit-code 1
-t 2 --python <script>`. No desktop/game control. First run
`tools/inspect_animals_r1.py`, then `tools/render_animals_review_r1.py`, then
ordinary Python `tools/preview_animals_r1.py`. Helpers preflight source hashes
against the provenance registry. Preserved imported scenes and manifests are in
ignored `work/animals_r1/`; do not run ordinary Python scripts from that scratch
directory because its existing `inspect.py` shadows the Python standard library.

Original skeletons, geometry, skin weights and action keys are unchanged. The
review uses world uniform scale0.32 for deer/stag,0.285 for wolf, orthographic
camera30° above the ground, Standard colour management, Cycles16 samples without
denoising, world strength0.75 and Sun2.5/10° softness. Review512/4.5=113.78px/m;
the native-scale board resamples to a provisional45.25px/m. These are proposed
settings, not approved final scale/light or proof of game integration.

Blender5.2 FBX import set Principled Alpha0 despite donor diffuse Alpha1 and no
alpha textures. Review explicitly restores opaque alpha1, preserving the raw
import scenes and failed review in `review_import_alpha_failed_r1/`. Transparent
images must be alpha-composited for inspection; invisible RGB is not artwork.

Downloads/Byzantine Animals R1 contains four-view idles, source-duration two-angle
GIFs for Idle/Walk/Gallop/Eating/Death, wolf Attack, and a native-scale board.
Complete source range is sampled, including the final settled death pose. Long
grazing clips share a GIF timeline; a shorter clip holds its final pose while the
longer one finishes. These are source-review samples, not a native sprite bank.

## Source clip coverage

All clips are30fps. The importer creates duplicate action names; select the
single-pipe `AnimalArmature|<clip>` action and its first action slot, disable NLA.
Do not stack duplicated actions or retarget these animals onto human rigs.

| Source | Reviewed primary clips | Other supplied clips |
|---|---|---|
| Deer,13 clips | Idle1–101, Walk1–36, Gallop1–17, Eating1–181, Death1–26 | Idle2/head-low, two hit reactions, headbutt/kick, jumps |
| Stag,13 clips | Idle1–101, Walk1–36, Gallop1–17, Eating1–364, Death1–34 | Idle2/head-low, two hit reactions, headbutt/kick, jumps |
| Wolf,12 clips | Idle1–101, Walk1–33, Gallop1–18, Eating1–77, Death1–33, Attack1–41 | Idle2/head-low, two hit reactions, jumps |

Source death ground penetration measured up to0.186m Deer,0.201m Stag,0.055m
Wolf. `render_animal_deaths_r2.py` reviews a bounded whole-model Z lift
`max(0,-0.004-source_min_z)` per sample, never new limb rotations or deformations.
All sampled vertices must remain above−0.00401m and lift below0.25m. Original
poses/keys remain intact. R1 is retained; R2 needs visual review and fractional
contact/timing validation before production. Small source toe penetration in
walking/galloping still requires evaluation at final sprite size. Do not call
the full lifecycle approved merely because the initial standing pose looks good.

## Next steps, in order

1. Author review of animal scale/light and source-motion previews, including
   grounded death R2. Follow main `art/ART_PROCESS.md`: full sprite export after
   the author approves the 3D clips.
2. Complete native gazelle/hyena phase, facing, alt, shadow and corpse-frame chart.
   Read `runtime/releases/animals_r1/README.md`. The native audit shows gazelle
   adults/young and several death bands; verify these semantically, do not guess.
3. Decide native sex/age versus saved cosmetic deer/stag variant mapping. The
   current two-entry visual bag is a provisional route, not a biology decision.
   Juveniles need correct scale/art. Births need proven parent/herd identity for
   palette inheritance; proximity or current dropdown cannot be used as a guess.
4. Freeze reviewed source inputs; export all needed directions/actions at native
   scale, validate crop/pivots, shadows, loops, corpses and native-bank coverage.
   Pack atlases with explicit1-based `frames.tsv` routing. No modulo/idle fallback.
5. Build from the candidate commit, fresh dependency/coexistence checks, then
   gated installation and author mixed-palette save/reload/hunting/predator QA.
   Keep L-28 open until actual in-game acceptance. No boar/bear scope creep.
## Animal animation scope -2026-10-08

Author: "Good, we only need animations to match what they have in-game".
Production animal art covers the actual native carrier states and facings only,
including its death/corpse alternatives. Source-library jumps, howl, extra
idles/hit reactions are optional unless used natively; a source inventory is
not a mandatory animation checklist. Native state routing must be verified.
## Current per-game animal animation checklist (2026-10-09)

Use [ANIMATION_CHECKLIST.md](ANIMATION_CHECKLIST.md) for the five current animal types, native-required versus conditional actions, per-action source/preview/author-review coverage, directional/juvenile/shadow requirements and unresolved carrier/frame mapping. Bear/boar shown native rest cycles are author-approved offline; approval is scoped in bear_boar_r1/AUTHOR_APPROVAL_2026-10-09.json. L-28 and technical/export/live acceptance remain open. Earlier intake-only bear/boar descriptions above are historical.
