# Speicherverlauf einer Spiel-exe beim Abspielen eines Replays (Schritt 7: DX8 gegen DX11).
# Startet die exe wie all-maps.py capture (ohne Bildaufnahme) und schreibt jede Sekunde
# Private Bytes und virtuelle Groesse (MB). Endet mit dem Spiel oder nach -MaxSek.
#   .\speicher-verlauf.ps1 -Exe generalszh-s7.exe -Replay all-maps\tournament-city.rep [-MaxSek 600]
param([Parameter(Mandatory)][string] $Exe, [Parameter(Mandatory)][string] $Replay,
      [string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test', [int] $MaxSek = 600)
$p = Start-Process -FilePath (Join-Path $GameDir $Exe) -WorkingDirectory $GameDir -PassThru `
     -ArgumentList '-win','-xres','1280','-yres','720','-mute','-noFPSLimit','-replay',$Replay
$max = 0
for ($t = 0; $t -lt $MaxSek -and -not $p.HasExited; $t++) {
    Start-Sleep -Seconds 1
    try { $p.Refresh(); $priv = [int]($p.PrivateMemorySize64 / 1MB); $virt = [int]($p.VirtualMemorySize64 / 1MB) } catch { break }
    if ($priv -gt $max) { $max = $priv }
    if ($t % 10 -eq 0) { "{0,4}s privat {1,5} MB  virtuell {2,5} MB" -f $t, $priv, $virt }
}
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; 'abgebrochen (Zeit)' } else { "Ende, Exit $($p.ExitCode)" }
"hoechster privater Speicher: $max MB"
