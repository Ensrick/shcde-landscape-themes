# Bear in-place locomotion R1

Author identified forward travel and a loop reset in the offline Bear Run.
The Walk shares this problem. [Failure review](FAILURE_REVIEW.md) distinguishes
the measured source defect, retained failed candidate and untested game path.

Use the isolated V2 scene described in PREPARE.json. Do not use the first
candidate. Both locomotion actions remain full original WildMesh3D animations;
new INPLACE_Walk/Run copies subtract a linear horizontal world displacement
from object location, transformed through the actual imported parent chain.
Native vertical movement, legs, skin, weights, UVs, rest bones, materials,
CONTACT_ROOT floor tracks and every pre-existing action stay protected.

Reproduce from the landscape repo using Blender 5.2, headless, two threads:

```text
blender --background --threads 2 --python-exit-code 3 --python tools/bear_inplace_r1_inspect.py
blender --background --threads 2 --python-exit-code 3 --python tools/bear_inplace_r1_build_v2.py --
blender --background --threads 2 --python-exit-code 3 --python tools/bear_inplace_r1_build_v2.py -- --audit
blender --background --threads 2 --python-exit-code 3 --python tools/bear_inplace_r1_render_v3.py
python tools/bear_inplace_r1_package_v4.py
```

Outputs are immutable: use a fresh round if they already exist. All executed
helpers are LF-frozen and SHA-registered before use. Inputs remain local, with
WildMesh3D Bear CC BY 4.0 provenance/attribution in CREDITS.md and
art/animals/bear_boar_r1. Original project recipe licence is UNDECIDED.

The saved audit compares all mesh vertices and world bone matrices against the
original translated source at quarter frames. It checks floor, net horizontal
loop drift, vertical preservation, original actions and geometry/rest signatures.
This is not proof of natural gait or installed-game synchronization. Complete
fixed-camera reviews use opposite 45/225-degree views, 30-degree elevation and
unchanged darker-brown source shader with the existing Eevee review lights.
The visible cross is a fixed world ground anchor, not the animated mesh center.
This is offline material review, not a Cycles production atlas.

The endpoint is rendered/audited, then omitted from playback because it repeats
the starting gait pose: Run 17 frames, Walk 51 frames at 30 fps. Both loops keep
the original period. Preview size changes because framing now fits stationary
locomotion instead of the old travel envelope; the model is not resized.

The updated 74-clip app preserves the other 72 records/media byte-for-byte.
New Run/Walk filenames and SHA identity prevent old review votes applying to
changed media. Adult deer/stag R2 foreleg acceptance is recorded separately in
../deer_leg_timing_r2/AUTHOR_APPROVAL_2026-10-10.json. Existing rest and unrelated
animal clips retain their identities. Prior current app is backed up before
deployment; APP_DEPLOYMENT.json and PACKAGE_RECEIPT.json identify those bytes.

Before production: audit locomotion clips for accumulated world travel, derive
cropped pivots from a fixed projected ground anchor, and match animation cadence
to actual native travel speed at final unit scale. Run's source stride is
4.37580 m over 0.56667 s; Walk 1.75032 m over 1.7 s. These are source measurements,
not prescribed game speeds. Preserve intentional local lunges/rest transitions;
do not apply loop travel removal indiscriminately to attack/death/nonloop actions.
Native frame/state/facing/shadow/age mapping,
author review of the corrected bear clips and installed-game QA remain OPEN.
No animal sprites, runtime/game installation or desktop control in this round.
