# R6 checkpoint audit — 2026-10-13

State: **PROPOSED, no installation**. Installed0.2.3 remains authoritative.
Scope is the author's boar request, including his latest “it should aggro the
group, similar to hyenas and wolves.” Normal close-melee reach is explicitly
approved. Literal occupancy collision is superseded.

Independent read-only reviews were performed by the boar_adapter_review_r6
agent, in addition to Astra's self-audit. These reviews found real defects;
they **did not authorize promotion**. Native/Mono/teardown gaps remain open.

| Finding | Evidence/correction | Current verification |
|---|---|---|
| Fatal damage could fail to alert survivors | Capture victim/group before damage; read same-global HP even in death/zero state | Native melee clamps HP0; actual game outcome still pending |
| Generic event Raise detours risk shared Mono bodies | Rejected design retained in ignored work; use exact nongeneric producer IL | Installed producer metadata insertion tests |
| Nullable IL operands/hidden DeclaringType caused startup exceptions | Actual production manipulators failed offline, then null-safe declared-property lookup fixed both | Corrected installed metadata manipulation passes |
| Trampoline publication raced activation | Manual Apply after publishing trampoline; shared engine monitor | Source reviewed; concurrent Mono execution/teardown pending |
| Foreign producer managers could be attributed to global HP | Pass and guard actual native argument0 on damage and spawn | Source and installed signatures; execution pending |
| Path cancellation readback incomplete | Validate size/offsets and reread targets/path1000bytes/flags/substep/timers/position | Actual installed Marshal guards pass; halt occupancy branch pending |
| Dead actors could freeze death updates | Actor false + nonlive forwards original; unsafe live identity freezes/faults | Source corrected; death progression pending |
| Projectile origins lacked persistent generation identity | Native source+generation, bounded per-slot dictionary, saved schema2 | Native field audit and source; save/load execution pending |
| Missing behavior key with boar tags looked ready | End-of-outer-load coherence check and explicit degraded capability | Source corrected; full lifecycle execution pending |
| Nested damage could blame outer projectile | Per-victim epochs invalidate overlapping instrumented invocations | Actual decision-class tests; arbitrary direct HP writes unresolved |
| Siege attackers excluded from retaliation | Contact remains human-only; verified-damage target may be nonhuman | Actual policy test; native siege response pending |
| Test projects shared apphost/intermediate outputs | Project-specific obj/bin roots; explicit exit-code guards stop after failed builds | Fresh build/tests pass; stale-DLL probe outputs not counted |

Offline corrected results: zero-warning0.2.4 candidate build;42 actual
policy/epoch checks;16 actual installed-layout/producer-manipulator checks;
9 log-gate grammar/verdict checks. Candidate ABI resolves all references and
six native sites without warnings/errors. Raw boar render944, native keys1200,
exact prior7792 rows and11 atlas bytes inherited; complete combined bank8992.

Dependency currency: official stable SE2.14.1, checked2026-10-13T21:51:53Z;
installed SHA b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780.
Native image SHA fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2.
Native 11e150 editor audit confirms mapper223/camel47 and mapper227/hyena87;
new tribe119c00 is called before mapper dispatch. Primary PE unwind fragments
are **not** asserted to be complete function bodies.

The silent game runner's physical-memory preflight remains blocked at roughly
5GiB free, below its7GiB floor. No launch, native writes to the game process,
desktop input, dependency replacement or game-install write occurred. No
installation receipt/rollback is claimed forR6. A native test and verified
session observations remain required; author gameplay acceptance remains open.

See README.md for remaining promotion gates. Neither this audit nor a renderer
receipt closes L-28-AI, L-28-ANIM or main C-LAND-03.
