<#
RETIRED (2026-12-04). This audit launcher started the game on the owner's desktop
(Start-Process, hidden window) and wrote a temporary steam_appid.txt into the game
folder, outside the shared launch rules in shcde-byzantine-mod CONVENTIONS.md
section 10 (private desktop, install lock, WORK_LOG claim, memory floors, restore).

The original script (Sol, 2026-10-03) is preserved unchanged in commit 699b396.
Its -landscape-trees-audit, -landscape-theme-audit and -landscape-art-audit flags
exist only in the old runtime/src (0.2.x) and its releases; the installed
legacy_compat build (0.4.x) has none of them, so no runner scenario replaces it.
Run game checks through shcde-byzantine-mod tools/selftest/run_headless.ps1;
a new audit becomes a scenario there.
#>
[CmdletBinding()]
param([Parameter(ValueFromRemainingArguments = $true)] $Ignored)
throw ('runtime/test-trees-headless.ps1 is retired: it launched the game outside the shared launch rules. ' +
    'Use shcde-byzantine-mod tools/selftest/run_headless.ps1 (see this file''s header). Nothing was started or changed.')
