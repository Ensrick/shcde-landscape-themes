# Render and stage existing lifecycle candidates. Never installs or launches the game.
[CmdletBinding()]
param(
    [ValidateSet('pine01', 'pine02', 'pine03', 'cypress01', 'cypress02', 'cypress03')]
    [string[]]$Tree = @('pine01', 'pine02', 'pine03', 'cypress01', 'cypress02', 'cypress03'),
    [ValidateSet('forest_r1', 'forest_r2', 'forest_r3', 'forest_r7')][string]$Round = 'forest_r1',
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe',
    [string]$Python = 'C:\Users\danjo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe',
    [switch]$SkipRender
)
$ErrorActionPreference = 'Stop'
$forestRoot = [IO.Path]::GetFullPath($PSScriptRoot)
$allTrees = @('pine01', 'pine02', 'pine03', 'cypress01', 'cypress02', 'cypress03')
foreach ($program in @($Blender, $Python)) {
    if (-not (Test-Path -LiteralPath $program -PathType Leaf)) { throw "Program not found: $program" }
}
foreach ($name in $Tree) {
    $candidate = Join-Path $forestRoot "candidates\$Round\$name"
    $manifestPath = Join-Path $candidate 'manifest.json'
    if (-not (Test-Path -LiteralPath $manifestPath)) {
        throw "Missing $name candidate. Follow FOREST_PIPELINE.md to build its sources/lifecycle first."
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    $sceneHash = (Get-FileHash -LiteralPath (Join-Path $candidate 'lifecycle.blend') -Algorithm SHA256).Hash
    if ($sceneHash -ine $manifest.scene_sha256) { throw "$name scene differs from its manifest; rebuild/check it first." }
    $metadataPath = Join-Path $forestRoot "review\$Round\$name\render_metadata.json"
    if (Test-Path -LiteralPath $metadataPath) {
        $metadata = Get-Content -LiteralPath $metadataPath -Raw | ConvertFrom-Json
        if ($metadata.scene_sha256 -ine $sceneHash) {
            throw "$name has stale render metadata. Review and invalidate its affected renders before continuing; this helper never deletes art."
        }
    }
}
# Check the saved editable scenes before exporting them; only one Blender process.
& $Blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 2 --python (Join-Path $forestRoot 'check_forest_lifecycle.py') -- --round $Round @Tree
if ($LASTEXITCODE -ne 0) { throw 'Saved-scene geometry checks failed.' }
foreach ($name in $Tree) {
    if (-not $SkipRender) {
        & $Blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 2 --python (Join-Path $forestRoot 'render_forest_review.py') -- --round $Round --tree $name
        if ($LASTEXITCODE -ne 0) { throw "$name rendering failed." }
    }
    & $Python (Join-Path $forestRoot 'pack_forest.py') --round $Round --tree $name
    if ($LASTEXITCODE -ne 0) { throw "$name atlas packing failed." }
    & $Python (Join-Path $forestRoot 'compose_forest_review.py') --round $Round --tree $name
    if ($LASTEXITCODE -ne 0) { throw "$name review composition failed." }
}
$complete = $true
foreach ($name in $allTrees) {
    if (-not (Test-Path -LiteralPath (Join-Path $forestRoot "review\$Round\$name\review_checks.json"))) { $complete = $false }
}
if ($complete) {
    & $Python (Join-Path $forestRoot 'finish_forest_review.py') --round $Round
    if ($LASTEXITCODE -ne 0) { throw 'Combined review verification failed.' }
} else {
    Write-Output 'Selected trees staged. Complete the other variants to produce the six-tree index.'
}
