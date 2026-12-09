# A3/A4: the user's 8-player battle with sound, Miles and OpenAL playlog exes side by side,
# normal speed. Writes D:\ZH-Messung\playlog\acht-<kind>\acht-spieler-ton.txt
param([int] $Frame = 22000, [string] $Replay = 'pruefluecken\acht-spieler-ton.rep')
$games = @{}
foreach ($kind in 'miles', 'openal') {
    $out = "D:\ZH-Messung\playlog\acht-$kind"
    Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force (Join-Path $out 'roh'), (Join-Path $out 'bild') | Out-Null
    $env:ZH_TEST_PLAYLOG = Join-Path $out 'roh'
    $a = @('-win', '-xres', 1280, '-yres', 720, '-replay', $Replay, '-captureFrames', $Frame, '-captureDir', (Join-Path $out 'bild'))
    $games[$kind] = Start-Process -FilePath "D:\ZH-Engine-Test\generalszh-$kind-playlog.exe" -ArgumentList $a -WorkingDirectory 'D:\ZH-Engine-Test' -PassThru `
        -RedirectStandardOutput (Join-Path $out 'out.txt') -RedirectStandardError (Join-Path $out 'err.txt')
}
Remove-Item Env:\ZH_TEST_PLAYLOG
$start = Get-Date
while (@($games.Values | Where-Object { -not $_.HasExited }).Count -gt 0) {
    if (((Get-Date) - $start).TotalMinutes -gt 30) { 'ZEITUEBERSCHREITUNG'; break }
    Start-Sleep -Seconds 5
}
foreach ($kind in $games.Keys) {
    $out = "D:\ZH-Messung\playlog\acht-$kind"; $p = $games[$kind]
    $log = Join-Path $out "roh\$($p.Id).txt"
    if (Test-Path $log) { Move-Item $log (Join-Path $out 'acht-spieler-ton.txt') -Force }
    $o = Get-Content (Join-Path $out 'out.txt') -Raw -ErrorAction SilentlyContinue
    "{0}: {1}, Bilder {2}" -f $kind, $(if ($o -match 'Mismatch') { 'MISMATCH' } else { 'kein Mismatch' }), @(Get-ChildItem (Join-Path $out 'bild') -Filter *.bmp).Count
}
"Dauer: {0:N0} s" -f ((Get-Date) - $start).TotalSeconds
