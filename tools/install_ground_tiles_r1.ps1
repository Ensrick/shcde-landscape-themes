param(
    [string]$GamePath = 'C:\Program Files (x86)\Steam\steamapps\common\Stronghold Crusader Definitive Edition',
    [switch]$Rollback
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$repo = [IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
$game = [IO.Path]::GetFullPath($GamePath).TrimEnd('\')
$plugins = Join-Path $game 'BepInEx\plugins'
$live = Join-Path $plugins 'LandscapeThemes'
$receiptPath = Join-Path $repo 'runtime\out\ground-r1-installed.json'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$utf8 = New-Object System.Text.UTF8Encoding($false)

function Assert-Closed {
    if (Get-Process -Name 'Stronghold Crusader Definitive Edition' -ErrorAction SilentlyContinue) {
        throw 'Close SHCDE before installing or restoring. No game process was stopped.'
    }
}
function Assert-Within([string]$Path, [string]$Root) {
    $full = [IO.Path]::GetFullPath($Path)
    $prefix = [IO.Path]::GetFullPath($Root).TrimEnd('\') + '\'
    if (-not $full.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path escapes its intended directory: $Path"
    }
    return $full
}
function Hash([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Files([string]$Root) {
    $map = @{}
    foreach ($file in Get-ChildItem -LiteralPath $Root -Recurse -File) {
        $key = $file.FullName.Substring($Root.Length + 1).Replace('\', '/')
        $map[$key] = Hash $file.FullName
    }
    return $map
}
function Assert-Files($Expected, [string]$Root) {
    $actual = Files $Root
    if ($actual.Count -ne $Expected.Count) { throw "File count changed in $Root" }
    foreach ($key in $Expected.Keys) {
        if (-not $actual.ContainsKey($key) -or $actual[$key] -ne $Expected[$key]) {
            throw "Installed file mismatch: $key"
        }
    }
}
function Other-Fingerprints {
    $map = @{}
    foreach ($root in @($plugins, (Join-Path $game 'BepInEx\config'))) {
        foreach ($file in Get-ChildItem -LiteralPath $root -Recurse -File) {
            if ($file.FullName.StartsWith($live + '\', [StringComparison]::OrdinalIgnoreCase)) { continue }
            $key = $file.FullName.Substring($game.Length + 1).Replace('\', '/')
            $map[$key] = "$($file.Length):$($file.LastWriteTimeUtc.Ticks)"
        }
    }
    return $map
}
function Save-Json([string]$Path, $Object) {
    [IO.Directory]::CreateDirectory((Split-Path $Path -Parent)) | Out-Null
    [IO.File]::WriteAllText($Path, ($Object | ConvertTo-Json -Depth 30) + "`n", $utf8)
}

Assert-Closed
if (-not (Test-Path -LiteralPath (Join-Path $game 'Stronghold Crusader Definitive Edition.exe'))) { throw 'Game directory not found' }
if ([IO.Path]::GetFullPath($live) -ne (Join-Path $game 'BepInEx\plugins\LandscapeThemes')) { throw 'Unexpected plugin target' }
$null = Assert-Within $live $plugins

if ($Rollback) {
    $oldReceipt = Get-Content -LiteralPath $receiptPath -Raw | ConvertFrom-Json
    $restore = Assert-Within (Join-Path $repo $oldReceipt.backup) (Join-Path $repo 'runtime\backups')
    $restoreFiles = @{}
    foreach ($p in $oldReceipt.previousFiles.PSObject.Properties) { $restoreFiles[$p.Name] = $p.Value }
    Assert-Files $restoreFiles $restore
    $save = Assert-Within (Join-Path $repo "runtime\backups\$stamp-ground-r1-rollback\plugin") (Join-Path $repo 'runtime\backups')
    [IO.Directory]::CreateDirectory((Split-Path $save -Parent)) | Out-Null
    Assert-Closed
    Move-Item -LiteralPath $live -Destination $save
    try { Move-Item -LiteralPath $restore -Destination $live; Assert-Files $restoreFiles $live }
    catch {
        if (Test-Path -LiteralPath $live) { Move-Item -LiteralPath $live -Destination ($save + '.failed') }
        Move-Item -LiteralPath $save -Destination $live
        throw
    }
    Save-Json (Join-Path $repo 'runtime\out\ground-r1-rollback.json') @{
        state = 'RESTORED'; restoredAt = (Get-Date).ToString('o'); restoredFiles = $restoreFiles
        removedReleaseBackup = $save.Substring($repo.Length + 1).Replace('\', '/')
        sourceReceipt = 'runtime/out/ground-r1-installed.json'
    }
    Write-Output 'Restored the previous landscape plugin; game was not launched.'
    return
}

Push-Location $repo
try {
    $dirty = & git status --porcelain -- runtime/releases/ground_r1 tools/install_ground_tiles_r1.ps1
    if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Release source or installer is uncommitted; commit before installing' }
    $commit = (& git rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve source commit' }
    $run = Assert-Within (Join-Path $repo "work\ground_tiles_r1\install_$stamp") (Join-Path $repo 'work')
    [IO.Directory]::CreateDirectory($run) | Out-Null
    $zip = Join-Path $run 'source.zip'
    & git archive --format=zip --output=$zip $commit runtime/releases/ground_r1
    if ($LASTEXITCODE -ne 0) { throw 'Source export failed' }
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $run 'source')
    $source = Join-Path $run 'source\runtime\releases\ground_r1'
    & dotnet build (Join-Path $source 'LandscapeThemes.csproj') -c Release --no-incremental "-p:GameDir=$game" | Tee-Object -FilePath (Join-Path $run 'build.log')
    if ($LASTEXITCODE -ne 0) { throw 'Committed build failed; game files unchanged' }
    $dll = Join-Path $source 'bin\Release\net481\LandscapeThemes.dll'
    if ([Diagnostics.FileVersionInfo]::GetVersionInfo($dll).FileVersion -ne '0.2.7.0') { throw 'Wrong DLL version' }

    $candidate = Join-Path $repo 'work\ground_tiles_r1\final_candidate'
    $package = Join-Path $repo 'work\ground_tiles_r1\theme_candidate'
    $pins = @{
        "$candidate\manifest.json" = '5d4f1b18444fcfba9e0b8fffcb52416886b5038d42cc154c4de2f5c0b65d250c'
        "$package\manifest.json" = '0a659474905d36daa4c09c102540862e28464ec97034c1c6704f0af2509affe2'
        "$package\terrain\manifest.json" = 'ae23f74521acef8f213d1c7e423e2e0f262364f7c5cbe6c3267a8739b8427b70'
    }
    foreach ($path in $pins.Keys) { if ((Hash $path) -ne $pins[$path]) { throw "Frozen manifest changed: $path" } }
    $frames = Get-Content -LiteralPath "$candidate\manifest.json" -Raw | ConvertFrom-Json
    foreach ($f in $frames.frames) {
        $path = Assert-Within (Join-Path $candidate $f.file) $candidate
        if ((Hash $path) -ne $f.sha256) { throw "Candidate PNG changed: $($f.file)" }
        if ($f.gm -eq 55 -and (Hash (Join-Path $package $f.file)) -ne $f.sha256) { throw 'Root macro package mismatch' }
    }
    $terrain = Get-Content -LiteralPath "$package\terrain\manifest.json" -Raw | ConvertFrom-Json
    foreach ($f in $terrain.files) {
        $path = Assert-Within (Join-Path "$package\terrain" $f.path) "$package\terrain"
        if ((Hash $path) -ne $f.sha256) { throw "Supplemental file changed: $($f.path)" }
    }
    if ($terrain.entries -ne 1809) { throw 'Incorrect supplemental count' }
    $root = Get-Content -LiteralPath "$package\manifest.json" -Raw | ConvertFrom-Json
    if (@($root.files.tile_land_macros.PSObject.Properties).Count -ne 912) { throw 'Incorrect macro count' }

    $previousInfo = Get-Content -LiteralPath "$live\info.json" -Raw | ConvertFrom-Json
    if ($previousInfo.GUID -ne 'LandscapeThemes') { throw 'Unexpected existing plugin' }
    $oldRows = @{}
    foreach ($line in Get-Content -LiteralPath "$live\themes\byzantine\terrain\frames.tsv") {
        if ($line.StartsWith('#') -or -not $line) { continue }
        $c = $line.Split("`t"); $oldRows["$($c[0])/$($c[1])"] = $line
    }
    $keys = @{}; $rocks = 0; $rows = 0
    foreach ($line in Get-Content -LiteralPath "$package\terrain\frames.tsv") {
        if ($line.StartsWith('#') -or -not $line) { continue }
        $c = $line.Split("`t"); $key = "$($c[0])/$($c[1])"
        if ($c.Count -ne 10 -or $keys.ContainsKey($key)) { throw 'Bad or duplicate supplemental row' }
        $keys[$key] = $true; $rows++
        if ($c[0] -in @('56', '9')) {
            $rocks++
            if ($oldRows[$key] -ne $line) { throw "Live rock/cliff row differs from preserved candidate: $key" }
            if ($c[2] -eq '0' -and (Hash (Join-Path "$live\themes\byzantine\terrain" $c[4])) -ne
                (Hash (Join-Path "$package\terrain" $c[4]))) { throw "Live rock/cliff PNG differs: $key" }
        }
    }
    if ($rows -ne 1809 -or $rocks -ne 772) { throw 'Incorrect selected terrain/rock counts' }
    $previousFiles = Files $live
    $otherBefore = Other-Fingerprints
    $stage = Join-Path $run 'plugin'
    [IO.Directory]::CreateDirectory($stage) | Out-Null
    $preserved = @{}
    foreach ($file in Get-ChildItem -LiteralPath $live -Recurse -File) {
        $key = $file.FullName.Substring($live.Length + 1).Replace('\', '/')
        if ($key -in @('LandscapeThemes.dll', 'info.json', 'themes/byzantine/manifest.json', 'themes/byzantine/frames.tsv') -or
            $key.StartsWith('themes/byzantine/tile_land_macros/') -or
            ($key.StartsWith('themes/byzantine/terrain/') -and $key -ne 'themes/byzantine/terrain/olive_atlas.png')) { continue }
        $destination = Join-Path $stage $key
        [IO.Directory]::CreateDirectory((Split-Path $destination -Parent)) | Out-Null
        Copy-Item -LiteralPath $file.FullName -Destination $destination
        $preserved[$key] = $previousFiles[$key]
    }
    $theme = Join-Path $stage 'themes\byzantine'
    Copy-Item -LiteralPath "$package\tile_land_macros" -Destination $theme -Recurse
    Copy-Item -LiteralPath "$package\manifest.json" -Destination $theme
    Copy-Item -LiteralPath "$package\terrain" -Destination $theme -Recurse -Force
    # The installed olive object is authoritative, even if a staged donor is older.
    Copy-Item -LiteralPath "$live\themes\byzantine\terrain\olive_atlas.png" -Destination "$theme\terrain\olive_atlas.png" -Force
    $oliveHash = Hash "$theme\terrain\olive_atlas.png"
    $oliveEntry = @($terrain.files | Where-Object path -eq 'olive_atlas.png')[0]
    if ($oliveEntry.sha256 -ne $oliveHash) {
        $oliveEntry.sha256 = $oliveHash
        $terrain | Add-Member -NotePropertyName installed_olive_preserved -NotePropertyValue $true -Force
        Save-Json "$theme\terrain\manifest.json" $terrain
    }
    $lines = @('# art=ground_r1 committed installer; native dimensions/pivots retained')
    foreach ($p in $root.files.tile_land_macros.PSObject.Properties | Sort-Object { [int]$_.Name }) {
        $v = $p.Value
        $lines += (@('tile_land_macros', $p.Name, $v.file, $v.w, $v.h,
            $v.pivotX.ToString([Globalization.CultureInfo]::InvariantCulture),
            $v.pivotY.ToString([Globalization.CultureInfo]::InvariantCulture)) -join "`t")
    }
    [IO.File]::WriteAllText("$theme\frames.tsv", ($lines -join "`n") + "`n", $utf8)
    Copy-Item -LiteralPath $dll -Destination "$stage\LandscapeThemes.dll"
    Copy-Item -LiteralPath "$source\info.json" -Destination "$stage\info.json"
    foreach ($key in $preserved.Keys) {
        if ((Hash (Join-Path $stage $key)) -ne $preserved[$key]) { throw "Preserved object changed: $key" }
    }
    $planned = Files $stage
    $backup = Assert-Within (Join-Path $repo "runtime\backups\$stamp-ground-r1-install\plugin") (Join-Path $repo 'runtime\backups')
    [IO.Directory]::CreateDirectory((Split-Path $backup -Parent)) | Out-Null
    if ([IO.Path]::GetPathRoot($backup) -ne [IO.Path]::GetPathRoot($live)) { throw 'Atomic swap requires the same drive' }
    Assert-Closed
    Assert-Files $previousFiles $live
    Move-Item -LiteralPath $live -Destination $backup
    try {
        Move-Item -LiteralPath $stage -Destination $live
        Assert-Files $planned $live
        foreach ($key in $preserved.Keys) {
            if ((Hash (Join-Path $live $key)) -ne $preserved[$key]) { throw "Live preserved object changed: $key" }
        }
    } catch {
        if (Test-Path -LiteralPath $live) { Move-Item -LiteralPath $live -Destination (Join-Path (Split-Path $backup -Parent) 'failed-plugin') }
        Move-Item -LiteralPath $backup -Destination $live
        throw
    }
    $otherAfter = Other-Fingerprints
    $otherChanged = @(@($otherBefore.Keys) + @($otherAfter.Keys) | Sort-Object -Unique | Where-Object {
        -not $otherBefore.ContainsKey($_) -or -not $otherAfter.ContainsKey($_) -or $otherBefore[$_] -ne $otherAfter[$_]
    })
    Save-Json $receiptPath @{
        state = 'INSTALLED'; installedAt = (Get-Date).ToString('o'); version = '0.2.7'
        sourceCommit = $commit; sourceSnapshot = 'runtime/releases/ground_r1'
        dllSha256 = $planned['LandscapeThemes.dll']; installedFiles = $planned
        previousVersion = $previousInfo.Version; previousFiles = $previousFiles
        backup = $backup.Substring($repo.Length + 1).Replace('\', '/')
        installRun = $run.Substring($repo.Length + 1).Replace('\', '/')
        frozenCandidateManifestSha256 = $pins["$candidate\manifest.json"]
        rootFrames = 912; supplementalFrames = 1809; groundMappings = 2721
        preservedObjectFileCount = $preserved.Count; preservedObjectHashes = $preserved
        unrelatedFilesTouchedByInstaller = @(); unrelatedFileFingerprintCount = $otherBefore.Count
        unrelatedConcurrentChangesObserved = $otherChanged
        liveAudit = 'Not run; author launches and tests'; acceptance = 'pending author in-game review'
    }
    Write-Output "INSTALLED 0.2.7 from $commit; $($planned.Count) verified files; $($preserved.Count) preserved files."
    Write-Output 'Receipt: runtime/out/ground-r1-installed.json. Rollback: tools/install_ground_tiles_r1.ps1 -Rollback.'
    if ($otherChanged.Count) { Write-Warning "Observed $($otherChanged.Count) concurrent changes outside this plugin; installer did not write those paths." }
} finally { Pop-Location }
