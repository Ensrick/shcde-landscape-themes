# Committed receipt gate failure — 2026-10-08

The first committed-blob gate against036412cf43 failed. No install or acceptance
followed that failure. The failure was the new gate's schema comparison, not a
recipe/source byte mismatch: intake records contain archive_member in addition
to path, sha256, bytes; registry file records intentionally contain only those
three input-identity fields. Comparing whole dictionaries could never pass.

Inspection of the actual committed deer and bear records confirms every ordered
path/hash/byte triple agrees exactly. Correct the comparator to the complete
registry identity schema and independently require each archive_member basename
to match its destination path. Retain exact15 recipe byte checks, source licence
checks, source preservation and geometry-sample assertions. No art floor,
deformation or approval criterion changes. The failed comparator remains in
commit036412cf43. This corrective commit must pass against actual Git blobs;
L-28 and all visual/native acceptance gates remain OPEN.
