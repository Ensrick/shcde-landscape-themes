# Historical terrain/tree result bundle, 2026-10-02 to 2026-10-03

This bundle makes four surviving historical result texts readable from a clone.
It records their PASS statements and stated limits; it does not establish current
installation, native behavior, performance or author acceptance. L-05 remains
open for current acceptance. No audit was rerun to assemble this bundle.

## What is preserved

The four `*-result.lf.txt` files are **derived portable transcriptions** of the
original result files. Only actual CRLF line endings were changed to LF; no
assertion, wording or literal escape was rewritten. The originals contain no
personal paths and required no redaction. The first two copies lose one byte
each; the other two are byte-identical to their originals.

`MANIFEST.json` preserves each complete original as Base64, with its original
repository-relative locator, byte length and SHA-256. It separately pins each
portable LF transcription. This retains recoverable original evidence while
allowing Git checkouts to convert text line endings. The manifest also contains
an explicitly derived selection of historical installation-receipt fields.
That projection is not the original receipt or an execution transcript.

| Result identifier (from directory name) | Assertion recorded in the result | Express limits |
| --- | --- | --- |
| tree-audit-20261002-173007 | Six shapes, 3,552 sprites, native placements, four rotations, stable variants and 148 lifecycle frames through both hooks. | Visual woodcutter and save/load playthrough remain user QA. |
| tree-audit-20261002-194556 | Views/lifecycle routing, reversible rendering and per-file theme persistence through map-to-play and save-file entry points. | No full skirmish battles or native harvesting/growth. |
| tree-audit-20261003-213431 | Managed draw/asset audit: 1,380 terrain entries, 1,684 reversible mappings, 148 olive frames and 3,552 forest frames. | Visual composition, native brush placement and map save/reload require separate review. |
| tree-audit-20261003-235435 | Managed draw/asset audit: 2,404 terrain entries, 112 house pieces, 2,820 mappings, 148 olive frames and 3,552 forest frames. | Also defers house placement/overlap and the preceding visual/native checks. |

The identifiers are locators, not independently verified execution timestamps.
The small result texts do not identify their producer source, executable, full
process logs or exact compiled inputs. Missing provenance is not reconstructed.

## Historical context and acceptance boundaries

The local `runtime/READINESS.md` associates these results with historical
0.2.0/0.2.2/0.2.4/0.2.6 work. It was untracked at collection; the manifest pins
its bytes as secondary contextual authority. It is not included or required to
read the result texts, and those version associations are not producer identity
proof embedded in the results.

That source document records house perspective/fit **rejected in game on
2026-10-04**. It also preserves three earlier unsuccessful runs: a fixed-delay
packet-wait failure before assertions (`tree-audit-20261002-194008`), startup exit
without a result and with cause unestablished (`tree-audit-20261003-161452`), and
the unresolved zero-native-tree-draw-packets fixture failure
(`tree-audit-20261003-162114`). This is a selected four-result bundle, not a
complete run history or a claim that those failures were corrected.

The historical `runtime/installed.json` projection records version 0.2.6,
Script Extender 2.12.0, two installed file hashes and dirty/untracked source.
Its `sourceCommit` is a recorded HEAD, **not exact compiled-source provenance**.
Its `gameStarted: false` is an installer-action field, not a verdict on the
separately described historical audits. The full receipt is not bundled: its
personal machine paths, large frame inventories and unrelated metadata are
omitted, with the selected JSON pointers and original receipt pin disclosed.
No independently verified receipt-to-result execution join is claimed.

Current author/native acceptance remains separate: corrected-version terrain
and trees, native brush placement, visual composition, houses, map save/load,
harvesting/growth, worker behavior and mixed-map play need their own evidence
and author verdict. [Repository instructions](../../../AGENTS.md) keep L-18 and
L-25 open. The [L-20 startup qualification](../../engineering/L20_STARTUP_TRANSACTION_2026-10-19.md)
covers startup/observer source behavior, not terrain acceptance. No art, runtime,
assets, installed files or author approvals were changed for this bundle.

## Read-only content verification

The following Python can be run from this directory. It checks the recoverable
originals and the canonical LF transcriptions, tolerating checkout CRLF only.
It does not rerun any historical game/audit or validate the original producer.

```python
import base64, hashlib, json
from pathlib import Path
m = json.loads(Path('MANIFEST.json').read_text(encoding='utf-8'))
for item in m['results']:
    original = base64.b64decode(item['original']['base64'], validate=True)
    assert len(original) == item['original']['bytes']
    assert hashlib.sha256(original).hexdigest() == item['original']['sha256']
    portable = Path(item['portable']['file']).read_bytes().replace(b'\r\n', b'\n')
    assert portable == original.replace(b'\r\n', b'\n')
    assert len(portable) == item['portable']['canonical_lf_bytes']
    assert hashlib.sha256(portable).hexdigest() == item['portable']['canonical_lf_sha256']
print('Historical bundle content hashes match; no execution/acceptance claim.')
```
