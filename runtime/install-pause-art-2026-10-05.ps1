<# Art-only local review checkpoint. Does not compile, start or stop the game.
   Keeps the existing DLL and plugin version; assigns a distinct art revision.
   Usage: ./runtime/install-pause-art-2026-10-05.ps1 -GamePath <game>
   Undo: add -RollbackReceipt <runtime/art-installed-2026-10-05.json>
#>
[CmdletBinding()]
param([string]$GamePath, [string]$RollbackReceipt)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
if (-not $GamePath) { $GamePath = $DefaultGamePath }
Assert-GameClosed
$repo = Split-Path $PSScriptRoot -Parent
$paths = Get-ThemePaths $GamePath
$target = Join-Path $paths.Target 'themes\byzantine'
$targetRoot = [IO.Path]::GetFullPath($target).TrimEnd('\') + '\'
function Checked-Path([string]$root, [string]$relative) {
    $full = [IO.Path]::GetFullPath((Join-Path $root $relative))
    if (-not $full.StartsWith([IO.Path]::GetFullPath($root).TrimEnd('\')+'\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path escapes intended root: $relative"
    }
    return $full
}
function Copy-Safe([string]$source, [string]$destination) {
    New-Item -ItemType Directory -Path (Split-Path $destination -Parent) -Force | Out-Null
    Copy-Item -LiteralPath $source -Destination $destination -Force
}
if ($RollbackReceipt) {
    $r = Get-Content -LiteralPath $RollbackReceipt -Raw | ConvertFrom-Json
    $backup = Checked-Path $repo $r.backup
    $retired = Join-Path $backup ('retired-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    foreach ($f in $r.files) {
        $dest = Checked-Path $target $f.path
        if ($f.previouslyExisted) {
            Copy-Safe (Checked-Path $backup ('previous\'+$f.path)) $dest
            if ((Get-Sha $dest) -ine $f.previousSha256) { throw "Rollback hash mismatch: $($f.path)" }
        } elseif (Test-Path -LiteralPath $dest) {
            $saved = Checked-Path $retired $f.path
            New-Item -ItemType Directory -Path (Split-Path $saved -Parent) -Force | Out-Null
            Move-Item -LiteralPath $dest -Destination $saved
        }
    }
    Write-Host 'Art checkpoint restored to its prior state. Game not launched.'
    exit
}
$info = Get-Content -LiteralPath (Join-Path $paths.Target 'info.json') -Raw | ConvertFrom-Json
if ($info.Version -ne '0.2.6') { throw 'This checkpoint targets installed LandscapeThemes 0.2.6 only.' }
$stage = Join-Path $repo 'work\pause_review_2026_10_05'
$manifest = Get-Content -LiteralPath (Join-Path $stage 'patch_manifest.json') -Raw | ConvertFrom-Json
$patch = Join-Path $stage 'patch'
$backup = Join-Path $PSScriptRoot ('backups\' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-pause-art')
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$dll = Join-Path $paths.Target 'LandscapeThemes.dll'
$dllHash = Get-Sha $dll
$before = Get-OthersFingerprint $paths
$plan = @()
foreach ($f in $manifest.files) {
    $src = Checked-Path $patch $f.path
    if ((Get-Sha $src) -ine $f.sha256) { throw "Staged hash mismatch: $($f.path)" }
    $dest = Checked-Path $target $f.path
    $exists = Test-Path -LiteralPath $dest
    $prior = if ($exists) { Get-Sha $dest } else { $null }
    if ($exists) { Copy-Safe $dest (Checked-Path $backup ('previous\'+$f.path)) }
    $plan += [pscustomobject]@{ path=$f.path; sha256=$f.sha256; source=$src; destination=$dest; previouslyExisted=$exists; previousSha256=$prior }
}
Assert-GameClosed
try {
    foreach ($f in $plan) {
        Copy-Safe $f.source $f.destination
        if ((Get-Sha $f.destination) -ine $f.sha256) { throw "Installed hash mismatch: $($f.path)" }
    }
    if ((Get-Sha $dll) -ine $dllHash) { throw 'The plugin DLL changed during the art-only checkpoint.' }
} catch {
    foreach ($f in $plan) {
        if ($f.previouslyExisted) { Copy-Safe (Checked-Path $backup ('previous\'+$f.path)) $f.destination }
        elseif (Test-Path -LiteralPath $f.destination) {
            $failed = Checked-Path $backup ('failed\'+$f.path)
            New-Item -ItemType Directory -Path (Split-Path $failed -Parent) -Force | Out-Null
            Move-Item -LiteralPath $f.destination -Destination $failed
        }
    }
    throw
}
$after = Get-OthersFingerprint $paths
$changed = @(Compare-Fingerprint $before $after)
$git = Invoke-Native 'git' @('-C', $repo, 'rev-parse', 'HEAD')
$receipt = [ordered]@{
    schema='landscape_art_checkpoint/1'; installed=$true; state='INSTALLED'; revision=$manifest.revision
    pluginVersion=$info.Version; sourceCommit=$git.Output.Trim(); installedAt=(Get-Date).ToString('o')
    backup=$backup.Substring($repo.Length+1); pluginDllSha256=$dllHash; gameStarted=$false
    patchManifestSha256=(Get-Sha (Join-Path $stage 'patch_manifest.json'))
    files=@($plan | ForEach-Object { [ordered]@{ path=$_.path; sha256=$_.sha256; previouslyExisted=$_.previouslyExisted; previousSha256=$_.previousSha256 } })
    validation=[ordered]@{ installedFilesVerified=$plan.Count; otherFilesCompared=$after.Count; otherFilesChanged=$changed; dllUnchanged=$true }
    omissions=@('Grey walls/towers: preview only; routing absent', 'Dimmer tree lighting: full lifecycle export pending', 'Grass: remaining sizes and mixed transitions pending', 'Latest AI A03 courtyard edit: guide removal and native calibration pending')
}
Write-Json (Join-Path $PSScriptRoot 'art-installed-2026-10-05.json') $receipt
Write-Json (Join-Path $backup 'receipt.json') $receipt
Write-Host "INSTALLED art revision $($manifest.revision): $($plan.Count) hash-verified files; DLL unchanged."
Write-Host "Other files compared: $($after.Count); changed: $($changed.Count). Backup: $backup"
Write-Host 'Game not launched. Receipt: runtime/art-installed-2026-10-05.json'
