<#
.SYNOPSIS
    Installs the Landscape themes plugin into the local game. Never starts the game.

.DESCRIPTION
    1. Refuses while the game is running.
    2. Builds the plugin in Release from scratch (a warning fails the install) and checks that the
       csproj, the plugin attribute and info.json carry the same version.
    3. Picks the Byzantine theme art: the real art in build\themes\byzantine\ when its
       manifest.json exists, otherwise the debug frames in runtime\out\debug-themes\byzantine\
       (made by tools\make_debug_frames.py when missing). Validates the manifest and writes the
       frames.tsv the plugin reads.
    4. Moves an earlier install (BepInEx\plugins\LandscapeThemes) into runtime\backups\<stamp>-install\
       (nothing is deleted), then copies in the DLL, info.json and the theme folder, checking every
       file's SHA-256. If a copy fails, the new folder is moved aside and the earlier one moved back.
    5. Checks that no other file under BepInEx\plugins or BepInEx\config changed, and records the
       install in runtime\installed.json. BepInEx writes BepInEx\config\LandscapeThemes.cfg itself
       at the next game start. Undo with rollback.ps1.

.PARAMETER GamePath
    The game folder. Default: the Steam install on C:.

.PARAMETER Art
    auto (default: real art when present, else debug), real, or debug.

.EXAMPLE
    pwsh -NoProfile -ExecutionPolicy Bypass -File runtime\install.ps1
#>
[CmdletBinding()]
param(
    [string]$GamePath,
    [ValidateSet('auto', 'real', 'debug')][string]$Art = 'auto'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
if (-not $GamePath) { $GamePath = $DefaultGamePath }
$runtime = $PSScriptRoot
$repo = Split-Path $runtime -Parent
$theme = 'byzantine'

Assert-GameClosed
$paths = Get-ThemePaths $GamePath
$extenderInfo = Join-Path $paths.Plugins '000shcdese\info.json'
if (-not (Test-Path -LiteralPath $extenderInfo)) { throw "The Script Extender is not installed: $extenderInfo is missing." }
$extenderVersion = (Get-Content -LiteralPath $extenderInfo -Raw | ConvertFrom-Json).Version
if ([version]$extenderVersion -lt [version]'2.0.0') { throw "Script Extender $extenderVersion is 1.x; this plugin is built for the 2.x ABI." }

# 1. Build from scratch -------------------------------------------------------------------------
Write-Host 'Building the plugin (Release, warnings are errors)...'
$build = Invoke-Native 'dotnet' @('build', (Join-Path $runtime 'LandscapeThemes.csproj'), '-c', 'Release', '-nologo',
    '--no-incremental', "-p:GameDir=$($paths.Game)")
if ($build.ExitCode -ne 0) { throw "The plugin build failed:`n$($build.Output)" }
if ($build.Output -notmatch '(?m)^\s*0 Warning\(s\)') { throw "The plugin build reported warnings:`n$($build.Output)" }

$info = Get-Content -LiteralPath (Join-Path $runtime 'info.json') -Raw | ConvertFrom-Json
$pluginSource = Get-Content -LiteralPath (Join-Path $runtime 'src\ThemePlugin.cs') -Raw
$pluginVersion = [regex]::Match($pluginSource, 'const string Version = "([0-9.]+)"').Groups[1].Value
$projectVersion = [regex]::Match((Get-Content -LiteralPath (Join-Path $runtime 'LandscapeThemes.csproj') -Raw), '<Version>([0-9.]+)</Version>').Groups[1].Value
if ($pluginVersion -ne $info.Version -or $projectVersion -ne $info.Version) {
    throw "Version mismatch: plugin '$pluginVersion', csproj '$projectVersion', info.json '$($info.Version)'."
}

# 2. Theme art ----------------------------------------------------------------------------------
$realDir = Join-Path $repo "build\themes\$theme"
$debugDir = Join-Path $runtime "out\debug-themes\$theme"
$hasReal = Test-Path -LiteralPath (Join-Path $realDir 'manifest.json')
if ($Art -eq 'real' -and -not $hasReal) { throw "No real art: $realDir\manifest.json is missing." }
$artKind = if ($Art -eq 'debug' -or ($Art -eq 'auto' -and -not $hasReal)) { 'debug' } else { 'real' }
$artDir = if ($artKind -eq 'real') { $realDir } else { $debugDir }
if ($artKind -eq 'debug' -and -not (Test-Path -LiteralPath (Join-Path $debugDir 'manifest.json'))) {
    Write-Host 'Making the debug frames...'
    $made = Invoke-Native 'py' @('-3', (Join-Path $runtime 'tools\make_debug_frames.py'))
    if ($made.ExitCode -ne 0) { throw "Debug frames could not be made:`n$($made.Output)" }
}
$manifestPath = Join-Path $artDir 'manifest.json'
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
if ($manifest.theme -cne $theme) { throw "$manifestPath is for theme '$($manifest.theme)', not '$theme'." }
if (-not $manifest.files) { throw "$manifestPath has no 'files'." }

$plan = New-Object System.Collections.Generic.List[object]
function Add-ToPlan([string]$source, [string]$relative) {
    $plan.Add([pscustomobject]@{ path = $relative; sha256 = (Get-Sha $source); bytes = (Get-Item -LiteralPath $source).Length; source = $source })
}
$tsv = New-Object System.Collections.Generic.List[string]
$tsv.Add("# theme=$theme art=$artKind")
$tsv.Add("# group`tid`tfile`tw`th`tpivotX`tpivotY (from manifest.json by install.ps1)")
$frameCount = 0
$skippedGroups = @()
$artRoot = [IO.Path]::GetFullPath($artDir).TrimEnd('\') + '\'
$inv = [Globalization.CultureInfo]::InvariantCulture
foreach ($group in $manifest.files.PSObject.Properties) {
    if ($group.Name -cne 'tile_land_macros') { $skippedGroups += $group.Name; continue }
    foreach ($entry in $group.Value.PSObject.Properties) {
        $id = 0
        if (-not [int]::TryParse($entry.Name, [ref]$id) -or $id -lt 1 -or $id -gt 1648) { throw "tile_land_macros frame id '$($entry.Name)' is not 1-1648." }
        $f = $entry.Value
        $file = ([string]$f.file).Replace('/', '\')
        $full = [IO.Path]::GetFullPath((Join-Path $artDir $file))
        if (-not $full.StartsWith($artRoot, [StringComparison]::OrdinalIgnoreCase)) { throw "Frame $id points outside the theme folder: $($f.file)" }
        if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { throw "Frame $id PNG is missing: $full" }
        if ([int]$f.w -le 0 -or [int]$f.h -le 0) { throw "Frame $id has no size in the manifest." }
        $rel = $full.Substring($artRoot.Length)
        Add-ToPlan $full "themes\$theme\$rel"
        $tsv.Add(('tile_land_macros{0}{1}{0}{2}{0}{3}{0}{4}{0}{5}{0}{6}' -f "`t", $id, $rel.Replace('\', '/'), [int]$f.w, [int]$f.h,
            ([double]$f.pivotX).ToString($inv), ([double]$f.pivotY).ToString($inv)))
        $frameCount++
    }
}
if ($frameCount -eq 0) { throw "$manifestPath lists no tile_land_macros frames." }
if ($skippedGroups.Count) { Write-Warning ("Not installed (only tile_land_macros is supported in this version): " + ($skippedGroups -join ', ')) }
$stage = Join-Path $runtime 'out\stage'
New-Item -ItemType Directory -Path $stage -Force | Out-Null
$tsvPath = Join-Path $stage 'frames.tsv'
[IO.File]::WriteAllText($tsvPath, ($tsv -join "`n") + "`n", $Utf8NoBom)
Add-ToPlan $tsvPath "themes\$theme\frames.tsv"
Add-ToPlan $manifestPath "themes\$theme\manifest.json"
Add-ToPlan (Join-Path $runtime 'bin\Release\net481\LandscapeThemes.dll') 'LandscapeThemes.dll'
Add-ToPlan (Join-Path $runtime 'info.json') 'info.json'

# 3. Swap the plugin folder ---------------------------------------------------------------------
$previous = Read-Record
$hadInstall = Test-Path -LiteralPath $paths.Target
$configExists = Test-Path -LiteralPath $paths.ConfigFile
$configExistedBefore = if ($previous -and $previous.config) { [bool]$previous.config.existedBeforePlugin } else { $configExists }
$git = Invoke-Native 'git' @('-C', $repo, 'rev-parse', 'HEAD')
$gitDirty = Invoke-Native 'git' @('-C', $repo, 'status', '--porcelain', '--', 'runtime', ':!runtime/installed.json')

$before = Get-OthersFingerprint $paths
$backup = New-BackupFolder 'install'
$moved = $null
if ($hadInstall) {
    New-Item -ItemType Directory -Path (Join-Path $backup 'plugins') | Out-Null
    $moved = Join-Path $backup 'plugins\LandscapeThemes'
    Move-Item -LiteralPath $paths.Target -Destination $moved
}
try {
    foreach ($p in $plan) {
        $destination = Join-Path $paths.Target $p.path
        New-Item -ItemType Directory -Path (Split-Path $destination -Parent) -Force | Out-Null
        Copy-Item -LiteralPath $p.source -Destination $destination
        if ((Get-Sha $destination) -ne $p.sha256) { throw "Hash mismatch after copying $($p.path)." }
    }
    $installedCount = @(Get-ChildItem -LiteralPath $paths.Target -Recurse -File).Count
    if ($installedCount -ne $plan.Count) { throw "Expected $($plan.Count) files in the plugin folder, found $installedCount." }
}
catch {
    $failure = $_.Exception.Message
    if (Test-Path -LiteralPath $paths.Target) {
        New-Item -ItemType Directory -Path (Join-Path $backup 'failed') -Force | Out-Null
        Move-Item -LiteralPath $paths.Target -Destination (Join-Path $backup 'failed\LandscapeThemes')
    }
    if ($moved) { Move-Item -LiteralPath $moved -Destination $paths.Target }
    throw "Install failed and was undone (the partial copy is in $backup\failed): $failure"
}

# 4. Prove nothing else changed, then record ----------------------------------------------------
$after = Get-OthersFingerprint $paths
$changed = @(Compare-Fingerprint $before $after)
Write-Json (Join-Path $backup 'backup.json') ([ordered]@{
    kind = 'install'; at = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
    holds = $(if ($hadInstall) { 'plugins\LandscapeThemes: the install that this install replaced' } else { 'nothing: there was no earlier install' })
    replacedRecord = $previous
})
Write-Json $RecordPath ([ordered]@{
    schema = 'landscape_themes_installed/1'
    installed = $true
    name = $info.Name
    version = $info.Version
    installedAt = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
    game = $paths.Game
    scriptExtender = $extenderVersion
    sourceCommit = $git.Output.Trim()
    uncommittedSourceChanges = @($gitDirty.Output -split "`r?`n" | Where-Object { $_ })
    pluginFolder = 'BepInEx\plugins\LandscapeThemes'
    theme = [ordered]@{ name = $theme; art = $artKind; source = $artDir; frames = $frameCount; notInstalledGroups = $skippedGroups }
    files = @($plan | Where-Object { $_.path -notlike 'themes\*\tile_land_macros\*' } |
        ForEach-Object { [ordered]@{ path = $_.path; sha256 = $_.sha256; bytes = $_.bytes } })
    frameFiles = [ordered]@{ count = $frameCount; bytes = (($plan | Where-Object { $_.path -like 'themes\*\tile_land_macros\*' } | Measure-Object -Property bytes -Sum).Sum) }
    config = [ordered]@{ path = 'BepInEx\config\LandscapeThemes.cfg'; existedBeforePlugin = $configExistedBefore }
    backup = $backup.Substring($repo.Length + 1)
    replacedEarlierInstall = [bool]$hadInstall
    validation = [ordered]@{
        build = '0 warnings, 0 errors (--no-incremental)'
        otherFilesCompared = $after.Count; otherFilesChanged = $changed
    }
    gameStarted = $false
})

Write-Host ("Installed {0} {1}: {2} files in BepInEx\plugins\LandscapeThemes, theme '{3}' with {4} {5} frames." -f
    $info.Name, $info.Version, $plan.Count, $theme, $frameCount, $artKind)
if ($hadInstall) { Write-Host "The earlier install was moved to $moved." }
if ($changed.Count -eq 0) { Write-Host "Other plugins and configs: $($after.Count) files compared, none changed." }
else { Write-Warning ("Files outside this plugin changed during the install (not by this script):`n" + ($changed -join "`n")) }
Write-Host 'Recorded in runtime\installed.json. The game was not started. Undo: runtime\rollback.ps1'
