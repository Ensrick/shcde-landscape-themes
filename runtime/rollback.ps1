<#
.SYNOPSIS
    Removes the Landscape themes plugin from the game in one command. Deletes nothing.

.DESCRIPTION
    Moves BepInEx\plugins\LandscapeThemes and BepInEx\config\LandscapeThemes.cfg (unless the config
    existed before the first install) into runtime\backups\<stamp>-rollback\. Refuses while the
    game is running and never starts it. Checks that no other file under BepInEx\plugins or
    BepInEx\config changed, and records the result in installed.json. install.ps1 puts it back.
    Maps saved with a theme keep their small theme entry; without the plugin they draw as Desert.

.PARAMETER GamePath
    The game folder. Default: the Steam install on C:.

.EXAMPLE
    pwsh -NoProfile -ExecutionPolicy Bypass -File runtime\rollback.ps1
#>
[CmdletBinding()]
param(
    [string]$GamePath
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
if (-not $GamePath) { $GamePath = $DefaultGamePath }
$repo = Split-Path $PSScriptRoot -Parent

Assert-GameClosed
$paths = Get-ThemePaths $GamePath
$previous = Read-Record
$configIsOurs = -not ($previous -and $previous.config -and $previous.config.existedBeforePlugin)
$hasPlugin = Test-Path -LiteralPath $paths.Target
$moveConfig = $configIsOurs -and (Test-Path -LiteralPath $paths.ConfigFile)
if (-not $hasPlugin -and -not $moveConfig) {
    Write-Host 'Nothing to roll back: the plugin is not installed.'
    return
}

$before = Get-OthersFingerprint $paths
$backup = New-BackupFolder 'rollback'
$movedFiles = @()
if ($hasPlugin) {
    $movedFiles += @(Get-ChildItem -LiteralPath $paths.Target -Recurse -File | ForEach-Object {
        [ordered]@{ path = 'plugins\LandscapeThemes\' + $_.FullName.Substring($paths.Target.Length + 1); sha256 = (Get-Sha $_.FullName) }
    })
    New-Item -ItemType Directory -Path (Join-Path $backup 'plugins') | Out-Null
    Move-Item -LiteralPath $paths.Target -Destination (Join-Path $backup 'plugins\LandscapeThemes')
}
if ($moveConfig) {
    $movedFiles += [ordered]@{ path = 'config\LandscapeThemes.cfg'; sha256 = (Get-Sha $paths.ConfigFile) }
    New-Item -ItemType Directory -Path (Join-Path $backup 'config') | Out-Null
    Move-Item -LiteralPath $paths.ConfigFile -Destination (Join-Path $backup 'config\LandscapeThemes.cfg')
}

if (Test-Path -LiteralPath $paths.Target) { throw "The plugin folder is still there: $($paths.Target)" }
if ($moveConfig -and (Test-Path -LiteralPath $paths.ConfigFile)) { throw "The config is still there: $($paths.ConfigFile)" }
foreach ($m in $movedFiles) {
    if ((Get-Sha (Join-Path $backup $m.path)) -ne $m.sha256) { throw "A moved file changed on the way: $($m.path)" }
}
$after = Get-OthersFingerprint $paths
$changed = @(Compare-Fingerprint $before $after)

$now = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
Write-Json (Join-Path $backup 'backup.json') ([ordered]@{
    kind = 'rollback'; at = $now
    holds = 'What the rollback took out of the game; install.ps1 builds and installs the plugin again.'
    files = $movedFiles.Count; removedRecord = $previous
})
Write-Json $RecordPath ([ordered]@{
    schema = 'landscape_themes_installed/1'
    installed = $false
    rolledBackAt = $now
    game = $paths.Game
    movedToBackup = $backup.Substring($repo.Length + 1)
    filesMoved = $movedFiles.Count
    configMoved = [bool]$moveConfig
    config = $(if ($previous) { $previous.config } else { $null })
    validation = [ordered]@{ otherFilesCompared = $after.Count; otherFilesChanged = $changed }
    lastInstall = $previous
    gameStarted = $false
})

Write-Host ("Plugin removed: {0} files moved to {1}. Nothing was deleted." -f $movedFiles.Count, $backup)
if ($changed.Count -eq 0) { Write-Host "Other plugins and configs: $($after.Count) files compared, none changed." }
else { Write-Warning ("Files outside this plugin changed during the rollback (not by this script):`n" + ($changed -join "`n")) }
Write-Host 'The game is back to its state before the plugin. The game was not started.'
