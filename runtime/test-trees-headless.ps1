<#
Windowless, opt-in tree integration audit on a disposable map. Never uses Steam
-applaunch, activates a desktop window, or stops an existing game. Saves only a
new test map inside the timestamped workspace audit directory.
Valve's development steam_appid.txt prevents RestartAppIfNecessary relaunching via
Steam with a startup-command confirmation: https://partner.steamgames.com/doc/sdk/api
Only a file created by this invocation is removed afterwards.
#>
[CmdletBinding()]
param([string]$GamePath, [int]$TimeoutSeconds = 420, [ValidateSet('Trees', 'Theme', 'Art')][string]$Scope = 'Trees')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
if (-not $GamePath) { $GamePath = $DefaultGamePath }
Assert-GameClosed
$paths = Get-ThemePaths $GamePath
$exe = Join-Path $paths.Game 'Stronghold Crusader Definitive Edition.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'Game executable missing.' }
if (-not (Get-Process -Name steam -ErrorAction SilentlyContinue)) { throw 'Steam must already be running. This script will not open it.' }
$record = Read-Record
if (-not $record.installed -or $record.version -ne '0.2.6') { throw 'Install LandscapeThemes 0.2.6 first; the source Art audit now checks its height and house package.' }
$consoleConfig = Get-Content -LiteralPath (Join-Path $paths.Game 'BepInEx\config\BepInEx.cfg') -Raw
$consoleSection = [regex]::Match($consoleConfig, '(?ms)^\[Logging\.Console\]\s*\r?\n(?<body>.*?)(?=^\[|\z)').Groups['body'].Value
if ($consoleSection -match '(?m)^Enabled\s*=\s*true\s*$') { throw 'BepInEx console must be disabled for a windowless run.' }
$out = Join-Path $PSScriptRoot ('out\tree-audit-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $out | Out-Null
$result = Join-Path $out 'result.txt'
$log = Join-Path $out 'unity.log'
$appIdPath = Join-Path $paths.Game 'steam_appid.txt'
$ownAppId = $false
$ownedGame = $null
try {
    if (Test-Path -LiteralPath $appIdPath) {
        if ((Get-Content -LiteralPath $appIdPath -Raw).Trim() -ne '3024040') { throw 'Existing steam_appid.txt has a different AppID; left unchanged.' }
    } else {
        $stream = [IO.File]::Open($appIdPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        try { $bytes = [Text.Encoding]::ASCII.GetBytes('3024040'); $stream.Write($bytes, 0, $bytes.Length) }
        finally { $stream.Dispose() }
        $ownAppId = $true
    }
    Assert-GameClosed
    $auditFlag = if ($Scope -eq 'Art') { '-landscape-art-audit' } elseif ($Scope -eq 'Theme') { '-landscape-theme-audit' } else { '-landscape-trees-audit' }
    $arguments = '-batchmode -nosound -silent-crashes ' + $auditFlag + ' "' + $result + '" -logFile "' + $log + '"'
    $ownedGame = Start-Process -FilePath $exe -WorkingDirectory $paths.Game -ArgumentList $arguments -WindowStyle Hidden -PassThru
    $deadline = [DateTime]::UtcNow.AddSeconds($TimeoutSeconds)
    Write-Host "Windowless tree audit PID $($ownedGame.Id); output: $out"
    while (-not $ownedGame.HasExited) {
        if ([DateTime]::UtcNow -gt $deadline) { throw 'Windowless tree audit timed out.' }
        $ownedGame.Refresh()
        if ($ownedGame.MainWindowHandle -ne 0) { throw 'Unexpected game window detected; stopping only this audit process.' }
        Start-Sleep -Milliseconds 500
    }
    $exitRecord = "PID=$($ownedGame.Id)`nExitCode=$($ownedGame.ExitCode)`nExitedAt=$((Get-Date).ToString('o'))`n"
    [IO.File]::WriteAllText((Join-Path $out 'process-exit.txt'), $exitRecord)
    if (-not (Test-Path -LiteralPath $result)) { throw "Game exited (code $($ownedGame.ExitCode)) without an audit result. Inspect $log" }
    $report = Get-Content -LiteralPath $result -Raw
    Write-Host $report
    if (-not $report.StartsWith('PASS:')) { throw "Tree integration failed. Inspect $out" }
} finally {
    # This Process object came directly from Start-Process; never stop by name.
    if ($ownedGame -and -not $ownedGame.HasExited) {
        Stop-Process -InputObject $ownedGame -Force
        $ownedGame.WaitForExit(10000) | Out-Null
    }
    if ($ownAppId -and (Test-Path -LiteralPath $appIdPath)) {
        if ((Get-Content -LiteralPath $appIdPath -Raw) -ceq '3024040') { Remove-Item -LiteralPath $appIdPath }
        else { Write-Warning 'Temporary steam_appid.txt was changed by something else; preserved it.' }
    }
    $bepLog = Join-Path $paths.Game 'BepInEx\LogOutput.log'
    if (Test-Path -LiteralPath $bepLog) { Copy-Item -LiteralPath $bepLog -Destination (Join-Path $out 'bepinex.log') }
}
