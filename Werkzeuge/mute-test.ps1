# Starts every test replay with the port exe and -mute, catches the game's console output
# (a replay mismatch prints "CRC Mismatch in Frame ...") and measures the loudness of each
# game through the Windows audio session meters. A control game without -mute runs for
# the first 15 seconds so the meter is proven to see game sound at all.
#
#   .\mute-test.ps1 -GameDir D:\ZH-Engine-Test -Exe generalszh-port.exe
#
# Needs peak.cs next to this script. A replay mismatch pauses the game, so a game that
# does not end within 25 minutes is reported as ZEITUEBERSCHREITUNG.
param([string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
      [string] $Exe = 'generalszh-port.exe',
      [string] $OutDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\mute-test'))
$ErrorActionPreference = 'Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'peak.cs')

$runs = [ordered]@{
  'messung1.rep' = 9000; 'messung-wasser.rep' = 4800; 'pruefluecken\bitter-winter.rep' = 2100
  'pruefluecken\blitze.rep' = 8000; 'pruefluecken\emp-patriot.rep' = 7800; 'pruefluecken\lights-out.rep' = 6000
  'pruefluecken\tournament-city.rep' = 13500; 'pruefluecken\wellen.rep' = 160; 'pruefluecken\winding-river.rep' = 2400 }

Remove-Item -Recurse -Force $OutDir -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $OutDir | Out-Null
function Start-Game([string] $replay, [int] $frame, [string] $name, [bool] $mute) {
    $dir = Join-Path $OutDir $name
    New-Item -ItemType Directory -Force $dir | Out-Null
    $a = @('-win', '-xres', 1280, '-yres', 720, '-noFPSLimit', '-replay', $replay,
           '-captureFrames', $frame, '-captureDir', $dir)
    if ($mute) { $a = @('-mute') + $a }
    Start-Process -FilePath (Join-Path $GameDir $Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru `
        -RedirectStandardOutput (Join-Path $OutDir "$name.out.txt") -RedirectStandardError (Join-Path $OutDir "$name.err.txt")
}

$games = @{}
foreach ($r in $runs.Keys) {
    $name = [IO.Path]::GetFileNameWithoutExtension($r)
    $games[$name] = Start-Game $r $runs[$r] $name $true
}
$control = Start-Game 'messung1.rep' 9000 'kontrolle-mit-ton' $false
$controlPid = "$($control.Id)"

$maxPeak = @{}
$start = Get-Date
while ($true) {
    $alive = @($games.Values | Where-Object { -not $_.HasExited })
    if ($control -and -not $control.HasExited -and ((Get-Date) - $start).TotalSeconds -gt 15) {
        Stop-Process -Id $control.Id -Force; $control = $null
    }
    if ($alive.Count -eq 0) { break }
    if (((Get-Date) - $start).TotalMinutes -gt 25) { "ZEITUEBERSCHREITUNG: $(($alive | ForEach-Object Id) -join ',')"; break }
    foreach ($line in [Peak]::Read()) {
        $pid_, $peak = $line.Split('=')
        $v = [double]$peak
        if (-not $maxPeak.ContainsKey($pid_) -or $maxPeak[$pid_] -lt $v) { $maxPeak[$pid_] = $v }
    }
    Start-Sleep -Milliseconds 250
}

"Kontrolle ohne -mute (Prozess $controlPid): lautester Wert $($maxPeak[$controlPid])"
foreach ($name in $games.Keys) {
    $p = $games[$name]
    $peak = if ($maxPeak.ContainsKey("$($p.Id)")) { $maxPeak["$($p.Id)"] } else { 'keine Tonsitzung' }
    $out = Get-Content (Join-Path $OutDir "$name.out.txt") -Raw -ErrorAction SilentlyContinue
    $mismatch = if ($out -match 'Mismatch') { 'MISMATCH: ' + ($out -split "`n" | Where-Object { $_ -match 'Mismatch' }) } else { 'kein Mismatch' }
    $pic = @(Get-ChildItem (Join-Path $OutDir $name) -File -ErrorAction SilentlyContinue).Count
    "{0}: lautester Wert {1}, {2}, Bilder {3}, Ende-Code {4}" -f $name, $peak, $mismatch, $pic, $p.ExitCode
}
"Alle Messwerte (Prozess=lautester Wert): " + (($maxPeak.GetEnumerator() | ForEach-Object { "$($_.Key)=$([math]::Round($_.Value,4))" }) -join ' ')
"Dauer: {0:N0} s" -f ((Get-Date) - $start).TotalSeconds
