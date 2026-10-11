# Wildlife identity and hunter contract R2 — 2026-10-10

**OBSERVED native defaults/selection; wildlife integration remains PROPOSED and
uninstalled.** This supersedes R1's hunter labels and its proposed extra hunter
carry metadata/controller. It does not revise approved animal artwork.

## Author's current decisions

- "Just make sure that when hunting our deer, they bring back a deer";
  "deer and stag, you got it." The author does not request another verification
  of the carry artwork. Both use the retained native deer-on-shoulders sequence.
- Wolves and bears use their **SH1:DE stats and behavior**. They are not merely
  cosmetic reskins. "If they are then, fine" permits native hyena values only
  where they actually match the requested wolf defaults.
- "The Bear will take the Lion slot." Use the Crusader lion carrier/editor slot
  for the Byzantine bear; do not copy SH1's numeric bear ID into Crusader.
- Boars are new animals. Replace the **camel GUI slot** with the boar entry in
  the Byzantine placement palette. This is not permission to use camel stats,
  camel behavior or a camel native carrier. Preserve ordinary camels elsewhere.
- Deer and stag are cosmetic variants of Crusader gazelles. Keep the existing
  hunting, meat, behavior, population and age mechanics. Preserve per-placement
  palette identity; changing the selected palette must not restyle placed animals.

## Wolves are not statistically equivalent to hyenas

Direct installed native table reads, guarded by independently captured managed
identities and exact binary hashes:

| Native default | SH1:DE wolf | Crusader DE hyena |
|---|---:|---:|
| Health | 5,000 | 12,000 |
| Ordinary melee to peasant | 50 | 100 |
| Movement delay | 2 | 2 |
| Arrow damage received | 4,000 | 4,000 |
| Bolt damage received | 10,000 | 10,000 |

Values are native engine integers, not UI health or damage per visible attack.
These read pristine on-disk defaults, not the author's active Tweaker overrides.
Equal delay or projectile damage does not establish equal AI behavior. Full
incoming/outgoing matrices are in [NATIVE_CONTRACT.json](NATIVE_CONTRACT.json).
The wolf must not inherit the hyena's higher HP/damage.

The same extraction retains the bear defaults: HP20,000; normal melee100;
arrow/bolt15,000 received; movement delay1. Crusader lion defaults differ:
HP12,000, arrow4,000, bolt10,000, movement delay2. Its native slot is only a
carrier, not the bear's stat/behavior specification.

Map corresponding troop types by their verified **names** across games. SH1
Wolf45/Bear47 correspond numerically to Crusader Lion45/Camel47. Never transplant
a matrix by row number. Crusader-exclusive opponents require an explicit
extension policy; the source data does not invent their SH1 counterparts.

## Deer and stag already select the correct native carry

R1 incorrectly called the smaller gray carcass "gazelle." Its frozen preview,
recipes and receipts remain historical evidence; their labels are superseded.
The smaller sequence is the **other-prey/goat carry**, not a separate gazelle
carry sequence. The original brown **deer** sequence is the one requested.

The actual hunter update performs the following selection, recorded with exact
native instructions in NATIVE_CONTRACT.json:

1. At pickup, validate the referenced prey's global ID, then compare its native
   type with44 (`CHIMP_TYPE_DEER`). A matching type sets the carry-selector to0;
   a non-deer type sets it to1. This is not the last target-query candidate.
2. In the carry state, selector0 chooses animation-group image257; selector1
   chooses image1673. These are the one-based starts of native atlas bands
   256–383 and1672–1799 respectively, with16 frames in each of8 facings.
3. Both Greek deer/stag visual records retain native type44 in the actual
   animals_r1 controller. Their variants therefore select the deer carry.
4. The animal renderer replacement only handles GM91/222. Hunter GM89 is
   forwarded unchanged. No additional hunter sprite hook or custom carry-save
   record is needed for this cosmetic deer/stag mapping.

Keep this native path, its pivots, current phase/facing, production and dropoff.
The author waived another carry-art review; do not spend another render round
on it. Wildlife frames/export/install and mixed-map integration still remain
open. This result does not claim the uninstalled wildlife plugin is in game.

## Reproduction and audit limits

```text
python tools/audit_wildlife_contract_r2.py --sh1 <SH1DE> --crusader <SHCDE> --output <new-json>
dotnet run --project tests/animals_r1/Kernel.csproj -c Release
```

The read-only extractor guards hashes, unique table reads, actual90-column
Crusader melee stride, native hunter branch and existing deer/stag carrier
assignment. It never loads a game library, writes the install or launches a
process from either game. Thirty existing production-record/scope/frame-table
checks pass; these do not prove live callbacks, new offspring or native AI.

Two development guards correctly stopped before output: a backwards decode
window began inside an instruction; the SH1 enum includes the named
`CHIMP_NUM_TYPES=70` sentinel. Failed recipes are retained locally under
work/animal_native_logic_r2. The correction decodes from the actual PE unwind
function boundary and validates/excludes only the named sentinel. Numerical
thresholds were not weakened. Final extraction succeeds on the actual binaries.

Self-audit: Astra, no independent reviewer implied. Official SE2.14.1 currency
was checked fresh and matches the installed hash; receipt is local under
work/animal_native_logic_r1/dependency-carry-20261010.json. This is currency only,
not activation/ABI/live acceptance. No game files or dependency versions changed.

Remaining executable work: species-aware persistent records/birth inheritance;
approved artwork's actual native state/facing/age/shadow export; per-instance
wolf/bear stat adapters and native behavior audit; boar contact/retaliation target
adapter with independently selected native carrier; editor entry replacement;
versioned committed deployment. Preserve every existing native animal on mixed
maps. L-28 and its gameplay/integration children remain open.

No new external art was imported. Native observations are Firefly proprietary
game data used for local research; no asset redistribution permission inferred.
