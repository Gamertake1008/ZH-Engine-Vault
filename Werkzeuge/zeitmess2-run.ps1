# Kollege 2026-12-18: "Wo geht die Zeit hin" - ein Replay mit der Mess-exe (zeitmess2-apply.py [+ zeitmess2-kamera-apply.py]).
# Immer nur EIN Spiel, nichts nebenher. Optionsdateien: Hash vorher/nachher.
#   powershell -ExecutionPolicy Bypass -File zeitmess2-run.ps1 -Name m1-kamera [-Kamera] [-Replay messung1] [-Ende 28700] [-XRes 1280 -YRes 720] [-Extra '-a','-b']
# Auswertung: python -I zeitmess2-auswertung.py D:\ZH-Messung\zeitmess2\<Name>.csv
param([Parameter(Mandatory)] [string] $Name, [switch] $Kamera, [switch] $Dichte, [string] $Replay = 'messung1', [string] $Ende = '28700',
      [int] $XRes = 1280, [int] $YRes = 720, [string[]] $Extra = @(),
      [string] $Exe = 'D:\ZH-Engine-Test-x64-3b\generalszh-zeitmess2.exe',
      [string] $Daten = 'C:\Users\leonh\Desktop\game', [string] $Mod = 'D:\ZH-Messung\release-7d939391b',
      [string] $OutDir = 'D:\ZH-Messung\zeitmess2')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laeuft schon ein Spiel.' }
$opt = 'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data'
$vorher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$dir = Join-Path $OutDir $Name
New-Item -ItemType Directory -Force $dir | Out-Null
$env:ZH_TEST_PROF = Join-Path $OutDir "$Name.csv"
$env:ZH_TEST_KEIN_FF = '1'
if ($Dichte) { $env:ZH_TEST_KAMERA = '2' } elseif ($Kamera) { $env:ZH_TEST_KAMERA = '1' } else { Remove-Item Env:ZH_TEST_KAMERA -ErrorAction SilentlyContinue }
$argumente = @('-setCwd', "`"$Daten`"", '-mod', "`"$Mod`"", '-win', '-xres', $XRes, '-yres', $YRes, '-mute',
    '-replay', "pruefluecken\$Replay.rep", '-ignoreReplaySyncErrors', '-captureFrames', $Ende, '-captureDir', "`"$dir`"") + $Extra
$t0 = Get-Date
$p = Start-Process -FilePath $Exe -WorkingDirectory (Split-Path $Exe) -ArgumentList $argumente -PassThru
"PID $($p.Id)" | Set-Content (Join-Path $OutDir "$Name.pid")
# GPU-Auslastung (Bordmittel typeperf, alle 1 s; Spalten der Spiel-PID wertet zeitmess2-gpu.py aus)
$gpuCsv = Join-Path $OutDir "$Name.gpu.csv"
Remove-Item $gpuCsv -ErrorAction SilentlyContinue
Start-Sleep 25  # erst nach dem Laden: typeperf loest * nur beim Start auf
$tp = Start-Process -FilePath typeperf -ArgumentList '"\GPU Engine(*engtype_3D)\Utilization Percentage"', '-si', '1', '-f', 'CSV', '-o', "`"$gpuCsv`"", '-y' -PassThru -WindowStyle Hidden
$code = if ($p.WaitForExit(3000000)) { $p.ExitCode } else { Stop-Process -Id $p.Id -Force; 'Zeitlimit' }
Stop-Process -Id $tp.Id -Force -ErrorAction SilentlyContinue
Remove-Item Env:ZH_TEST_PROF, Env:ZH_TEST_KAMERA, Env:ZH_TEST_KEIN_FF -ErrorAction SilentlyContinue
$nachher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
$optOk = (($vorher -join '|') -eq ($nachher -join '|'))
"{0}: exit={1}, {2:N0} s, Optionen unveraendert={3}" -f $Name, $code, ((Get-Date) - $t0).TotalSeconds, $optOk
