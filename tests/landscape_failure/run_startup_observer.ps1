param([string]$SourceRoot,[string]$FrozenRoot,[string]$TestRoot,[string]$Boundary,[string]$Adapter,[string]$Output)
$ErrorActionPreference='Stop'
$files=@($Boundary,"$TestRoot/StartupChecks.cs","$TestRoot/StartupObserverChecks.cs",$Adapter)
foreach($name in @('PaletteMap','VegetationIdentity','FallPlayback')){$files+="$FrozenRoot/$name.cs"}
foreach($name in @('ThemeMapLifecycle','ThemeState','PlacementPalettes','TileSwap','TreeSwap','ThemePlugin','ThemeRuntime')){$files+="$SourceRoot/$name.cs"}
if(Test-Path -LiteralPath $Output){throw 'Fresh result required'}
Add-Type -Path $files -CompilerOptions '/unsafe','/nowarn:0649' -ErrorAction Continue
if(-not ('NativeObserverProbe' -as [type])){exit 2}
$result=[NativeObserverProbe]::Run()
[IO.File]::WriteAllText($Output,($result|ConvertTo-Json -Depth 8)+"`n",[Text.UTF8Encoding]::new($false))
@{passed=$result.Passed;rows=$result.Rows.Count;failed=@($result.Rows|Where-Object {-not $_.Passed}).Count}|ConvertTo-Json -Compress
if(-not $result.Passed){exit 1}
