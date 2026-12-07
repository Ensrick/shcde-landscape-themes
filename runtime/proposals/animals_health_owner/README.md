# Shared-health draft source proposal

This is a draft source proposal based on Animals0.2.3.3 source998cab00.
Status: NOT FOR INSTALL. The current release under animals_r5_mpgate2 is unchanged.
No installation or activation is provided. Existing SE and multiplayer guards
are preserved; no additional runtime hold or permission boundary is introduced.
The project is not packable. A build checks binary contracts, not native behavior.

## Ownership and compatibility

AnimalHealthPolicy contributes via the existing public APIShared.Health owner.
It registers during LibraryLoaded before a mission, stays disabled until runtime
construction plus a subsequent successful local Start, and denies unknown,
conflicting, loading, retired, replayed and real-multiplayer contexts. It reads
prepared immutable metadata values without the render/save monitor. All metadata
writers and serialization retain one owner monitor. End/BeforeLoad retire stale
identities; Start preserves freshly loaded palette metadata.

All direct/default HP writes and their table-restoration ownership are removed
together. A native12000 basis requests5000 for Hyena/wolf and20000 for an exact
Greek lion/bear record. Other/custom maxima and untagged lions return None.
APIShared owns original bases, one-shot generation freezing, health fraction,
percentage caches and saves. The current SE binary whitelist is byte-identical.
The existing palette format and ordered serialization are unchanged.

The internal runtime constructor now requires the retained policy, and the
internal melee-table interface no longer contains HP methods. No public
APIShared ABI changes or implementation-source imports are made. Existing
General.Enabled and Diagnostics.TraceFrames keys retain their defaults.

Behavior intentionally differs from old polling: nearest-away rounding and a
positive living minimum1 replace truncation-to-zero; later tags/settings cannot
rewrite a completed generation. Old Animals.Palettes archives contain no original
HP basis, so no invented migration reader or reverse calculation is supplied.
The framework leaves those legacy missions, later spawns and resaves ineligible.
Policy order0 retains other owners' documented later fixed/final-factor authority.

## Holds before a future release

Native creation event coverage, parent metadata availability and ordering before
one-shot health processing remain unqualified. The existing Create Post route now
inherits prepared parent metadata, while later appearance reconciliation cannot
repair HP for a generation that already returned None. Resolve missing native
producer routes without a late HP writer or classifying every lion as a bear.

Legacy-save eligibility needs an explicit supported migration decision backed by
verified original maxima, or an explicit new-game/shared-ledger-only release
contract. Do not derive originals from already modified health. Melee, projectile,
speed and the retained private art/placement/load hooks require separate native
qualification. This health source work does not certify them or multiplayer.

Source remains NOT FOR INSTALL pending the above qualification, applicable
source/build/ABI checks, bounded applied-stat readback and silent installed
launch/scenario verification. Author visual/feel acceptance remains separate.
There is no installer, release payload or activation switch here.

## Local compilation

Build this project with the existing .NET SDK9 and Framework4.8.1 reference pack,
setting GameDir to the user's installed game. Public APIShared and SE DLLs are
normal binary references with Private=false; none is copied, patched or rebuilt.
Directory.Build.props supplies only project-local relative source/output defaults.
Override output paths in the launched child process for a guarded build. Follow
the repository resource and build-environment rules. Do not run this plugin.

The unheld private core passed the two expected failure controls (eight existing
writer/tag/dispose failures and three pre-review policy failures) and54 corrected
managed checks. Its complete net481 product compiled against installed public
APIShared0.73.4 and official SE2.14.6. The health fixture passed120 checks, the multiplayer gate48 and the plugin
lifecycle wiring28. Those fixtures expose declared native/Unity/lifecycle
boundaries and do not prove native startup, combat, multiplayer or game saves.
The portable project compiled against the real installed dependencies with zero
warnings/errors. The four-second compile used about124 MiB peak aggregate
commitment under a256 MiB Job ceiling; this is a bounded build measurement, not a
game-memory or performance verdict. Its six source postimages match the qualified
core byte-for-byte. Native ordering and game/save behavior remain unverified.
