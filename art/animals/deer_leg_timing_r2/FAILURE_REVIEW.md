# L-28-LEG scope extension review

Requested: remove abrupt bent-foreleg returns across the remaining adult deer
and stag clips and present all actions in the existing review app. No game
installation or animal-model redesign was requested.

Failed source chain: smooth Quaternius hoof trajectory -> unconstrained target
three-link IK branch -> abrupt local bend/hoof rotations -> skinned foreleg dips
-> contact-root compensation -> encoded media -> app. Original complete-clip
quarter-frame inventory reproduces the failure before encoding. Sign changes
are absent; fixing quaternion hemisphere alone is insufficient.

Frozen extension failures are distinct from that original failure:

| Trial | First failed gate | Cause and correction |
|---|---|---|
| Broad builder V1, deer/stag | Head-low goal beyond measured fixed-length reach | R3 idle/walk calibration was incorrectly assumed universal; V2 projects only unreachable goals with a logged bounded displacement, never stretches bones |
| Builder V2, deer Eating | 12cm absolute root-lift guard | That guard came from Idle/Walk; grazing's unchanged source body already requires 12.27cm. V3 compares the actual same-frame baseline skin and limits *additional* lift |
| Builder V2, stag | Interrupted, not a completed or accepted output | Stopped only our identified child after recognizing the contact-contract scope error; no foreign process touched |

No failed/superseded trial is promoted. The selected saved source is V3; death
has a separate hemisphere-aware quaternion smoother, while folded rest actions
are retained exactly. Inspect/render/package helpers for earlier candidate paths
were registered but never executed when their prerequisite builder failed.
The first packager draft was superseded before execution to use the full
512-pixel viewport, avoiding a crop risk to stag antlers and death props.

Reopened baseline/candidate audit: every complete action, eighth-frame skeleton,
quarter-frame skin, real world shortest rotation arcs, exact original actions,
UV/mesh/weights/rest signature, fixed native bone lengths, floor and arrow floor.
Every selected comparison passes its recorded gates. Absolute floor/length/scale
checks remain; per-action rotation/stretch regression uses the unchanged source
as a reference, and does not certify its pre-existing localized defects.

Important limits: not every maximum ankle-downward velocity decreases. Stag
Eating/Death and the very quiet second idles can have somewhat different root
contact motion. The major reduction is the branch-driven rotation impulse and
foreleg distortion; whole-motion author review is still required. Death retains
the original final pose and its localized folded skin/stretch risks. The original
Walk hindquarter issue remains. Numerical passes do not certify natural anatomy.

Prevention: inventory every actual routed clip before choosing a repair; scope
reach/contact contracts by pose family, retain original actions, audit saved
geometry between keys, preserve already-approved clean motions, check full
camera envelopes and every decoded frame, bind media and verdicts to SHA-256.
No issue closure until corrected-version author verification. Native game
mapping, fawn correction and installed testing remain separate open work.
