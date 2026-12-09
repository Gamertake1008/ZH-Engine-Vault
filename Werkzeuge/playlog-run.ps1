# Aufgabe A3: alle 11 Pruef-Replays MIT Ton (kein -mute), in normaler Geschwindigkeit (ohne
# -noFPSLimit, weil isCurrentlyPlaying an der echten Abspielzeit haengt), mit einer Playlog-exe
# (playlog-apply.py). Schreibt <OutDir>\<replay>.txt (frame handle 0|1) und meldet Mismatch.
#   .\playlog-run.ps1 -Exe generalszh-miles-playlog.exe -OutDir D:\ZH-Messung\playlog\miles-1
param([string] $Exe, [string] $OutDir, [string] $GameDir = 'D:\ZH-Engine-Test', [int] $MaxMinutes = 30)
$ErrorActionPreference = 'Stop'
$runs = [ordered]@{
  'pruefluecken\messung1.rep' = 9000; 'pruefluecken\messung-wasser.rep' = 4800; 'pruefluecken\bitter-winter.rep' = 2100
  'pruefluecken\blitze.rep' = 8000; 'pruefluecken\emp-patriot.rep' = 7800; 'pruefluecken\lights-out.rep' = 6000
  'pruefluecken\tournament-city.rep' = 13500; 'pruefluecken\wellen.rep' = 160; 'pruefluecken\winding-river.rep' = 2400
  'pruefluecken\textur-schatten.rep' = 9900; 'pruefluecken\acht-farben-2.rep' = 14023 }
Remove-Item -Recurse -Force $OutDir -ErrorAction SilentlyContinue
$raw = Join-Path $OutDir 'roh'
New-Item -ItemType Directory -Force $raw | Out-Null
$env:ZH_TEST_PLAYLOG = $raw
$games = [ordered]@{}
foreach ($r in $runs.Keys) {
    $name = [IO.Path]::GetFileNameWithoutExtension($r)
    $dir = Join-Path $OutDir "bild-$name"
    New-Item -ItemType Directory -Force $dir | Out-Null
    $a = @('-win', '-xres', 1280, '-yres', 720, '-replay', $r, '-captureFrames', $runs[$r], '-captureDir', $dir)
    $games[$name] = Start-Process -FilePath (Join-Path $GameDir $Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru `
        -RedirectStandardOutput (Join-Path $OutDir "$name.out.txt") -RedirectStandardError (Join-Path $OutDir "$name.err.txt")
}
Remove-Item Env:\ZH_TEST_PLAYLOG
$start = Get-Date
while (@($games.Values | Where-Object { -not $_.HasExited }).Count -gt 0) {
    if (((Get-Date) - $start).TotalMinutes -gt $MaxMinutes) { 'ZEITUEBERSCHREITUNG'; break }
    Start-Sleep -Seconds 5
}
foreach ($name in $games.Keys) {
    $p = $games[$name]
    $log = Join-Path $raw "$($p.Id).txt"
    if (Test-Path $log) { Move-Item $log (Join-Path $OutDir "$name.txt") -Force }
    $out = Get-Content (Join-Path $OutDir "$name.out.txt") -Raw -ErrorAction SilentlyContinue
    $mm = if ($out -match 'Mismatch') { 'MISMATCH' } else { 'kein Mismatch' }
    $lines = if (Test-Path (Join-Path $OutDir "$name.txt")) { (Get-Content (Join-Path $OutDir "$name.txt") | Measure-Object -Line).Lines } else { 0 }
    "{0}: {1}, {2} Aufrufe" -f $name, $mm, $lines
}
"Dauer: {0:N0} s" -f ((Get-Date) - $start).TotalSeconds
