# L-18 / L-25: new trees retain desert art in 0.4.1

2026-10-07, reviewer Astra (self-audit, not independent review).
Status: **open**. Source/art approvals preserved; no claim of in-game correction.
Standing failure protocol: main repository FAILED_CHANGE_REVIEW.md and
ENGINEERING_REVIEW.md. Earlier terrain incident remains separately preserved.

## Author result and frozen evidence

“Ok ground seems to be working, setting trees does not. It's still desert trees”.
Credit this as partial ground confirmation, not complete brush/save/rotation
acceptance. Trees FAILED live review on0.4.1, source2411252. All2814 installed
files match its receipt. Current session log preserved before modification;
collection00:05:58 UTC Oct8, known boundary, no concurrent log change.
[Sanitized evidence](L18_tree_r4_evidence.json) pins receipt, log, dependencies
and native-emulator results. Raw files remain local under ignored work/.

Actual log: art loaded, tree atlas ready, editor tree hook entered24 times;
record_tree absent. Ground record8508 and themed resolve20045. This localizes
failure before tree style registration, without proving which particular tree
or coordinates the author placed (R4 did not log that detail).

## Contract and acceptance matrix

| Requirement | Candidate evidence | Live check still required |
|---|---|---|
| Future-placement dropdown selects new tree art | actual create subscription + TreeSwap final assignment tests | choose Byzantine, place each native tree button; Greek counterparts appear |
| Changing selection leaves existing trees unchanged | production ghost/world separation + mixed metadata tests | adjacent desert/Greek trees; flip dropdown both ways |
| Ground fix retained | all unrelated source contents pinned; art/data untouched | previously working adjacent ground styles remain working |
| Native placement rejection preserved | no-op editor test; original forwarding once | click occupied/blocked cells without recoloring old trees |
| Growth/deletion uses correct original identity | actual callbacks exercised; native slot contract audited | growth/harvesting/deletion/replanting without neighbouring recolor |
| Four facings and native lifecycle images | actual TreeSwap logical-coordinate routing, harvest image and shadow tests | rotate; wind, fall, harvest and shadows in game |
| Map styles persist independently | production MapSaveData callbacks with mixed records | save/reload, then Skirmish; separate map contains no inherited styles |

Previous0.4.1 placements have no tree metadata; the new build cannot infer their
intended style from ground or the currently selected menu without violating
the preservation contract. Test **new placements**. Old trees remain native.

## Production-path audit

1. Existing hash-guarded native observer verifies CrusaderDE.dll before palette
   hooks. Installed SE dll is separately hash/metadata checked by preflight.
2. Native editor RVA6e2c0 calls spawn107390. Spawn returns allocation slot:
   coordinates stored at manager+slot*156+0x86/0x88. Vegetation struct begins
   manager+24+slot*156, so fields are0x6e/0x70. Slot0 reserved. Native delete and
   growth likewise multiply their ID by156; growth disassembly10834b confirms.
3. Installed public TryGetVegetationById reads array[id-1]. Span exposes the
   same array starting manager+24. Older TreeLifecycleProbe.ApiIdAt documented
   the difference, but the placement/growth/delete code failed to reuse it.
4. R4 compares the preceding entry against event coordinates/type and returns.
   R5 reads native slot from the span, validates ABI/bounds/live/global identity
   and checks actual coordinate/type before recording. No native memory writes,
   no additional detours, no widened forwarding or global sprite replacement.
5. Tree style persists by logical coordinates/type, not pooled draw ID.
   TreeSwap converts display coordinates through getMapTile; native original
   draws first, then the private replacement is assigned for recorded styles.
   Editor ghost selection is excluded during real world draws and restoration.
6. R5 applies the same identity adapter to delete/growth. Invalid nested parent
   cannot inherit the outer scope; finally restores editor/growth scopes.
7. Palette revision invalidates tree cache. R4 emitted a log on every refresh
   while painting ground. R5 retains refresh behavior but counts it in bounded
   snapshots; all counters remain switchable. Native state/resources unchanged.

| Finding | Severity / confidence | Remediation and gap |
|---|---|---|
| Native slot passed to API one-based accessor | High, proven code defect; strong fit to live missing records | shared adapter create/delete/growth; author must confirm corrected pixels |
| checked long→int throws for invalid return | Medium, reproduced boundary failure; not seen in live log | long bounds validated before cast; fail closed |
| Live source tests omitted tree identity adapter | High process failure, proven | same production placement and renderer compiled against documented boundaries; native fixture executes allocation itself |
| Successful startup misleading about tree operation | High observability gap | independent pre/post, invalid slot, mismatch, record/native/themed, resolve and assign counters |
| Ground painting causes repetitive tree logs | Medium, observed log flood | bounded aggregate refresh/entry counters; no frame-time claim |
| Startup rollback/cache/lifecycle/performance risks | Prior L-20..24 remain open | diagnostic correction only; no general release certification |

## Causal regression and limits

Native emulator runs real shipped spawn allocation/field/return code for slots
1,7,3999. It retains code/static tables, supplies runtime row/global inputs, and
skips only the final indirect visual-initialization call after fields are written.
An initial fixture incorrectly initialized global ID at0x3665f80; assertion
failed and was corrected to the instruction's0x3665f84 before any deployment.
The native slot result is independent of a manually rewritten allocation model.

The same21 tests compile actual R4/R5 PlacementPalettes, PaletteMap, TreeSwap
and FallPlayback. R4 **11 pass /10 fail**; R5 **21 pass /0 fail**. Covers native
slot boundaries, real create/delete/growth subscriptions, blocked/pre/loading/
invalid/dead/coordinate mismatch events, exception cleanup, mixed serialization,
ground preservation, final sprite/material, four rotations, native/ghost
coexistence, unavailable art, harvest image and black shadow. Test doubles
replace installed hooks, SE singleton, cache and Unity renderer; they do not
install detours, decode images, execute a GPU, simulate worker paths or exercise
real archives. **This does not establish in-game acceptance.**

12 installed-SE checks pin hash/stride/offsets, actual public subtraction/span
and event dispatch signatures. Four release checks protect R4 ground/component
source contents, metadata and frozen installation. R5 runner retains all nine
previous suites, adding these five. Installer additionally runs22 native terrain
cell cases. It reuses the tested two-leaf transaction/rollback, exports committed
source and required fixtures, checks game closed and protects every art file.

## Diagnostics and next test

Five-second aggregate snapshots now contain tree_create_pre/post,
tree_create_invalid_slot, tree_create_identity_mismatch, record_tree,
record_tree_byzantine/native, tree_growth_parent/invalid_slot,
tree_delete_record, tree_resolve_themed/native, tree_sprite_assigned and cache
refresh/entry totals. These are observations, not proof of visible correctness.
No per-tree hot-loop output or desktop/game input. Locks/read snapshots have
unmeasured overhead tracked in L-24. Collector preserves the next log; no user
debugging commands are required.

Use the committed-source R5 installer when the game is closed. Only DLL/info
are owned; backup0.4.1 and generated receipt establish exact installation state.
Do not close L-18/L-25 until corrected-version author review and all relevant
acceptance conditions are met. Other audited release blockers stay open.

## Installation record

0.4.2 INSTALLED from `6bf50885593dbc41aa8f2c94f07b11c2a6647e05` at `2026-10-08T00:24:00.411447+00:00`.
Receipt: `runtime/out/tree-repair-r5-installed.json`. All14 committed-export
suites and22 native terrain cases pass; separate post-install hash read verifies
all2814 leaves,2812 art/data unchanged. Other-plugin stat changes: none.
Only DLL/info patched;0.4.1 backup `backups/landscape-repair-20261008-002310Z/plugins/LandscapeThemes`.
The earlier running-game attempt deferred before writes, all2814 hashes intact;
after the process exited installation proceeded with closed-game checks.
No game launch/desktop input. Author review of corrected new-tree placements
and complete lifecycle/persistence matrix remains pending; L-18/L-25 open.
