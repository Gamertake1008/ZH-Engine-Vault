# Aufgabe 18: alle 11 Pruef-Replays an ihren Pruef-Frames (wie multi-check-11.ps1) mit der Zaehl-exe,
# Lauf a und b, je 11 gleichzeitig. Protokolle D:\ZH-Messung\effzaehl\<lauf>\<replay>.txt
param([string[]] $Laeufe = @('a', 'b'), [string] $Exe = 'generalszh-effzaehl.exe')
$runs = [ordered]@{
  'messung1' = '300,900,1800,3600,5400,7200,9000'; 'messung-wasser' = '600,1200,1800,2400,3000,3600,4200,4800'
  'bitter-winter' = '300,900,1200,1800,2100'; 'blitze' = '576,1358,2136,6340,7000,8000'
  'emp-patriot' = '3600,3750,5850,6000,6750,7050,7800'; 'lights-out' = '300,2100,2400,4200,5400,5700,6000'
  'tournament-city' = '2100,3300,5100,5260,5400,6900,9900,10200,11400,12600,13500'; 'wellen' = '60,80,100,120,140,160'
  'winding-river' = '600,900,1500,2100,2400'; 'textur-schatten' = '1550,5400,6900,7100,7500,7800,8500,9000,9500,9900'
  'acht-farben-2' = '5648,10195,12300,12509,12760,14023' }
$opt = Join-Path $env:USERPROFILE 'OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data\Options_Instance02.ini'
$h0 = (Get-FileHash $opt).Hash
foreach ($l in $Laeufe) {
    $out = "D:\ZH-Messung\effzaehl\$l"
    Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $out | Out-Null
    $games = @{}
    foreach ($n in $runs.Keys) {
        $env:ZH_TEST_EFFLOG = Join-Path $out "$n.txt"
        $dir = Join-Path $out "bild-$n"; New-Item -ItemType Directory -Force $dir | Out-Null
        $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit', '-replay', "pruefluecken\$n.rep", '-captureFrames', $runs[$n], '-captureDir', $dir)
        $games[$n] = Start-Process -FilePath "D:\ZH-Engine-Test\$Exe" -ArgumentList $a -WorkingDirectory 'D:\ZH-Engine-Test' -PassThru
    }
    Remove-Item Env:\ZH_TEST_EFFLOG
    $start = Get-Date
    while (@($games.Values | Where-Object { -not $_.HasExited }).Count -gt 0) {
        if (((Get-Date) - $start).TotalMinutes -gt 25) { "ZEITUEBERSCHREITUNG $l"; break }
        Start-Sleep -Seconds 3
    }
    foreach ($n in $runs.Keys) {
        $lines = @(Get-Content (Join-Path $out "$n.txt") -ErrorAction SilentlyContinue).Count
        "{0} {1}: {2} Zeilen (erwartet {3})" -f $l, $n, $lines, $runs[$n].Split(',').Count
    }
    "Lauf {0}: {1:N0} s" -f $l, ((Get-Date) - $start).TotalSeconds
}
"Options_Instance02.ini unveraendert: " + ((Get-FileHash $opt).Hash -eq $h0)
