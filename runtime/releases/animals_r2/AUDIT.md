# Animal installation audit — 2026-10-11

Reviewer: Astra, **self-audit**, with independent subagent native boar review.
This is the first actual custom animal art installation, not proof of a live fix.

Author identified a context failure: approved animals replace native editor animal
slots when Byzantine future-placement mode is selected. They do not require a
new map-wide toggle. Earlier documentation/export milestones were not installation.
Existing0.4.2 placement contracts were read from the installed assembly before
implementation. The separate plugin wraps only the existing native animal entry
point and leaves LandscapeThemes and all troop plugins untouched.

Production records kernel:34 checks covering mixed styles, duplicate creates,
recycled global identity, variant exhaustion, transactional malformed-save refusal,
unwind/thread-local capture and exact native draw keys. Installed bindings:43
metadata checks pin SE hash/version, landscape members, managed wrapper/load/draw
signatures, one-based IDs and all read named native fields. These tests do **not**
execute the real native/Unity event path. Live hook activation, save lifecycle,
offspring and animation cadence are explicitly pending author review.

The full pack requires7792 native variant/frame keys,8facings, source/atlas hashes,
stable ground pivots and no clipped alpha bounds. The first4-sample Cycles floor
pass failed the alpha bounds gate; its noise is preserved as failed output.
Correction is a fresh body-only export plus clean flattened native-style shadow.
A second alpha gate caught wide adult views and bear falls exceeding the initial
canvas. Canvas is now doubled while world pixel scale is preserved; packing crops
transparent padding and deduplicates identical rectangles. No body is resized by pose.
Approved blend geometry/actions are untouched. Original final-size images are
inspected before install. Scalar defaults are named-table derived; no cross-game
numeric unit ID reuse and no native pointer-offset guesses.

Native boar review verifies26 pinned binary anchors and two altered-binary refusal
tests. Native search can write shared scratch state; generic melee can independently
assign reciprocal victim targets; pursuit persists independently. A setup-only
filter or guessed per-tick target clearing is not safe. Boar remains uninstalled.

Driver is created on Unity's main thread; native readiness callback only sets a
flag. Delayed palette startup logs once. Initialization failure restores native
behavior; art errors disable custom draw; balance errors stop scanning without
spamming. Destroy detaches callbacks/hooks/subscriptions and releases art.

Installer builds only committed exports, checks official dependencies and owned
atlas hashes, refuses existing config/target upgrades, uses the shared atomic lock,
preserves unrelated fingerprints, produces backups/readback receipts and runs the
whole-install ABI/native audit. No desktop input or game launch. Author checks in
README remain open regardless of installation success.
