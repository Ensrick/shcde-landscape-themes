# Greek migration: duplicate-selector failure

## Failed specification and preserved evidence

Author, 2026-10-17: “When I launch the game, now I see two dropdowns, the
byzantine/regular and the European/regular one. Yours isn't working as a plugin
for it, and you left duplicate functionality in the byzantine expansion mod.”
Follow-up: “The agent working on the other one is trying to fix a freeze, but I
don't want to see a duplicate dropdown again.” Full migration remains **OPEN**.

Expected: Framework owns the only landscape dropdown; Greek becomes its content
provider. Selection changes future placement only. Forbidden: another legacy
menu, rewriting placed content, losing old saves/animals, or competing changes
to the Framework during its freeze investigation.

Preserved before mutation under ignored `work/greek_single_menu/baseline/`:
session log SHA256 `D47C9924A2F940B4A290F32537BE026C892962107377A82E7A5456B087BB0228`,
LandscapeThemes0.4.2 DLL `A944C7C400C04D14F1BD95138F29158351C27502E1C6A0BF187A7A4099C5D017`,
info/config and exact Framework DLL/config fingerprints. Existing art was not
copied or modified; 2,812 local theme files remain recorded in the Greek inventory.

## Cause and test gap

Fact: the installed legacy `ThemeButton.Update` calls `Attach`, which constructs
its own Noesis ComboBox. Framework0.3.1 independently constructs its selector.
The Greek0.1.0 scaffold was not installed and public pack registration handles
presentation only, not world placement. Its isolated registration/catalogue tests
never established migration or tested both installed menu creators together.
The previous setup checkpoint was insufficient for the requested behavior.
No evidence here attributes the separate Framework freeze to this menu.

## Narrow correction, not completed migration

The pinned installed legacy assembly is adapted offline with an auditable Cecil
recipe in `tools/legacy_menu_retirement/`. Version0.4.2.1 makes `Update` and
`Attach` inert, adds one constructor retirement notice and changes release
metadata. Rendering, save identities, placement hooks, tree lifecycle and the
animal reflection bridge remain. `ThemeButton.InEditor` is preserved. Disabling
the whole legacy plugin would break protected behavior and is not the correction.

No Framework source/DLL/config changes, new dropdown, art edits, game launch,
desktop input or dependency update are part of this correction. The Framework
must still gain a generic provider and Greek resources/legacy identity/animal
bridge migration. Removing the old selector does not provide new Greek painting
through the Framework; do not claim it does. Never restore an old DLL just to
make the old menu available again.

## Verification and self-audit (Astra)

- Actual old production assembly reproduces the two-stage menu creation path;
  verification rejects it. Corrected Update/Attach contain only `ret`.
- All other293 executable methods and634 normalized metadata entries preserved;
  the original constructor is exact except one bounded `LogInfo` sequence.
- Five actual-assembly regression cases pass, including wrong-baseline refusal,
  deterministic reproduction and refusal to overwrite an existing candidate.
  An injected unrelated Start-method change is rejected by the preservation gate.
- Warnings-as-errors build:0 errors/0 warnings. Candidate native AbiCheck: PASS,
  one pre-existing BepInEx version warning, two unchanged native sites.
- No new native memory access, identity writes, save formats or detours. This is
  a self-audit, not an independent review or Unity/Noesis live execution.

SE currency was checked against the official GitLab API at11:01UTC: installed
2.14.1 remains behind2.14.2. No update was performed. The limited retirement adds
no SE API integration or requirement; it removes an existing UI path on the
unchanged compatible stack. The requested provider promotion remains blocked
by separately tracked currency/integration gates; this is not a currency PASS.

Deployment must use a committed export and only two owned leaves (DLL/info),
the shared install lock, closed-game check, exact baseline hashes, backup/rollback,
unchanged-other-files inventory and whole-install native ABI. The release's
installation record must distinguish staging from installation.

## Remaining live acceptance

Author checks: one Framework selector only after a fresh start and editor
re-entry; existing mixed Greek terrain/trees/animals retain appearance; the
Framework owner's freeze correction is reviewed separately. Keep this incident
open until that verdict. Full Greek migration is a separate open requirement.
