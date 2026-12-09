# A3 / Aufgabe 22: Playlog-Laeufe EINZELN (nur ein Spiel gleichzeitig), mit Ton, normale Geschwindigkeit.
# Gegenprobe zur Vermutung, dass 11 gleichzeitige Spiele Miles die Kanaele nehmen.
#   powershell -File a3-einzeln.ps1 -Runs miles-einzeln-1,openal-einzeln-1 -Names messung-wasser,bitter-winter,wellen
param([string[]] $Runs = @('miles-einzeln-1', 'openal-einzeln-1'), [string[]] $Names = @('messung-wasser', 'bitter-winter', 'wellen'))
$ends = @{ 'messung1' = 9000; 'messung-wasser' = 4800; 'bitter-winter' = 2100; 'blitze' = 8000; 'emp-patriot' = 7800
  'lights-out' = 6000; 'tournament-city' = 13500; 'wellen' = 160; 'winding-river' = 2400; 'textur-schatten' = 9900; 'acht-farben-2' = 14023 }
$exes = @{ 'miles' = 'generalszh-miles-playlog.exe'; 'openal' = 'generalszh-openal-playlog.exe' }
foreach ($r in $Runs) {
    $out = Join-Path 'D:\ZH-Messung\playlog' $r
    Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue
    $raw = Join-Path $out 'roh'; New-Item -ItemType Directory -Force $raw | Out-Null
    foreach ($n in $Names) {
        $dir = Join-Path $out "bild-$n"; New-Item -ItemType Directory -Force $dir | Out-Null
        $env:ZH_TEST_PLAYLOG = $raw
        $a = @('-win', '-xres', 1280, '-yres', 720, '-replay', "pruefluecken\$n.rep", '-captureFrames', $ends[$n], '-captureDir', $dir)
        $p = Start-Process -FilePath (Join-Path 'D:\ZH-Engine-Test' $exes[$r.Split('-')[0]]) -ArgumentList $a -WorkingDirectory 'D:\ZH-Engine-Test' -PassThru `
            -RedirectStandardOutput (Join-Path $out "$n.out.txt") -RedirectStandardError (Join-Path $out "$n.err.txt")
        Remove-Item Env:\ZH_TEST_PLAYLOG
        $start = Get-Date
        while (-not $p.HasExited) {
            if (((Get-Date) - $start).TotalMinutes -gt 20) { "ZEITUEBERSCHREITUNG $r $n"; Stop-Process $p; break }
            Start-Sleep -Seconds 3
        }
        $log = Join-Path $raw "$($p.Id).txt"
        if (Test-Path $log) { Move-Item $log (Join-Path $out "$n.txt") -Force }
        $o = Get-Content (Join-Path $out "$n.out.txt") -Raw -ErrorAction SilentlyContinue
        "{0} {1}: {2}, {3:N0} s" -f $r, $n, $(if ($o -match 'Mismatch') { 'MISMATCH' } else { 'kein Mismatch' }), ((Get-Date) - $start).TotalSeconds
    }
}
