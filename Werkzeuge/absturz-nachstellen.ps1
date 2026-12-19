# Spielt ein Replay mit einer exe ab (Kamera optional auf dichteste Armee), Zeitlimit; meldet Absturzabbild und Ende.
#   powershell -ExecutionPolicy Bypass -File absturz-nachstellen.ps1 -Exe generalszh-zm-neu.exe -Replay absturz-build52 -Kamera 2
param([string] $Exe, [string] $Replay, [int] $Kamera = 0, [int] $Minuten = 25, [int] $Ende = 200000,
      [string] $ExeDir = 'D:\ZH-Engine-Test-x64-3b', [string] $Daten = 'C:\Users\leonh\Desktop\game',
      [string] $Mod = 'D:\ZH-Messung\release-81db7ee7e', [string] $OutDir = 'D:\ZH-Messung\absturz')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laeuft schon ein Spiel.' }
$opt = 'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data'
$vorher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
$dumps = @(Get-ChildItem "$opt\CrashDumps" -ErrorAction SilentlyContinue | ForEach-Object Name)
$dir = Join-Path $OutDir ([IO.Path]::GetFileNameWithoutExtension($Exe) + "-$Replay")
New-Item -ItemType Directory -Force $dir | Out-Null
$env:ZH_TEST_KEIN_FF = '1'
if ($Kamera) { $env:ZH_TEST_KAMERA = "$Kamera" } else { Remove-Item Env:ZH_TEST_KAMERA -ErrorAction SilentlyContinue }
$a = @('-setCwd', "`"$Daten`"", '-mod', "`"$Mod`"", '-win', '-xres', 1280, '-yres', 720, '-mute',
       '-replay', "pruefluecken\$Replay.rep", '-ignoreReplaySyncErrors', '-captureFrames', $Ende, '-captureDir', $dir)
$t = Get-Date
$p = Start-Process -FilePath (Join-Path $ExeDir $Exe) -ArgumentList $a -WorkingDirectory $ExeDir -PassThru
"PID $($p.Id)"
$letzteCpu = 0; $still = 0
while (-not $p.HasExited -and ((Get-Date) - $t).TotalMinutes -lt $Minuten) {
    Start-Sleep 10
    try { $cpu = (Get-Process -Id $p.Id).CPU } catch { break }
    if ($cpu - $letzteCpu -lt 0.5) { $still++ } else { $still = 0 }
    $letzteCpu = $cpu
    if ($still -ge 6) { 'CPU steht seit 60 s (Replay-Ende oder Haenger)'; break }
}
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; 'beendet per PID' } else { "Ende-Code $($p.ExitCode)" }
"{0:N0} s" -f ((Get-Date) - $t).TotalSeconds
$neu = @(Get-ChildItem "$opt\CrashDumps" -ErrorAction SilentlyContinue | Where-Object { $dumps -notcontains $_.Name } | ForEach-Object FullName)
if ($neu.Count) { "NEUES ABSTURZABBILD: $($neu -join ', ')" } else { 'kein neues Absturzabbild' }
$nachher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
"Optionen unveraendert=$((Compare-Object $vorher $nachher) -eq $null)"
