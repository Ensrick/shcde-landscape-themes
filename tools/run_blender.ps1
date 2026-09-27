# Run tools/render_ground.py in background Blender at below-normal priority and wait for it.
param([Parameter(Mandatory)][string]$Type, [string]$Only = "", [int]$Samples = 24, [int]$TimeoutSec = 3600, [string]$Extra = "")
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$root = Split-Path -Parent $PSScriptRoot
$log = Join-Path $root "work\render_$Type.log"
$args = @("-b", "--factory-startup", "--python-exit-code", "1", "-P", "`"$root\tools\render_ground.py`"", "--", "--type", $Type, "--samples", $Samples)
if ($Extra) { $args += $Extra.Split(" ") }
if ($Only) { $args += @("--only", $Only) }
$p = Start-Process -FilePath $blender -ArgumentList $args -RedirectStandardOutput $log -RedirectStandardError "$log.err" -NoNewWindow -PassThru
$p.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal
if (-not $p.WaitForExit($TimeoutSec * 1000)) { $p.Kill(); Write-Output "TIMEOUT"; exit 2 }
Write-Output ("exit " + $p.ExitCode + ", rendered " + (Select-String -Path $log -Pattern "^RENDERED" | Measure-Object).Count)
exit $p.ExitCode
