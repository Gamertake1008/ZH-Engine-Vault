# Variante von sync-pruef.ps1: Release-Daten per -setCwd/-mod, ein Spiel nach dem anderen; acht-farben-2 nur bis 6300 (bleibt mit Release-Daten bei 6349 stehen).
# Runs test replays with -mute -ignoreReplaySyncErrors, at most $Parallel games at once
# (the user works on this PC), and reports the first "CRC Mismatch in Frame" per replay.
#   powershell -Command "& 'sync-pruef.ps1' -Exe generalszh-x64math.exe -OutDir D:\ZH-Messung\sync-x64math -Names 'messung1','blitze'"
param([string] $GameDir = 'D:\ZH-Engine-Test-x64-3b', [string] $Daten = 'C:\Users\leonh\Desktop\game', [string] $Mod = 'D:\ZH-Messung\release-7d939391b',
      [string] $Exe = 'generalszh-x64math.exe',
      [string] $OutDir = 'D:\ZH-Messung\sync-pruef',
      [string[]] $Names = @(),
      [int] $Parallel = 1)
$ErrorActionPreference = 'Stop'
$ends = [ordered]@{ 'messung1' = 9000; 'messung-wasser' = 4800; 'bitter-winter' = 2100; 'blitze' = 8000
  'emp-patriot' = 7800; 'lights-out' = 6000; 'tournament-city' = 13500; 'wellen' = 160; 'winding-river' = 2400
  'textur-schatten' = 9900; 'acht-farben-2' = 6300 }
if ($Names.Count -eq 0) { $Names = @($ends.Keys) }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$queue = [System.Collections.Queue]::new(); $Names | ForEach-Object { $queue.Enqueue($_) }
$running = @{}; $start = Get-Date
while ($queue.Count -gt 0 -or $running.Count -gt 0) {
    while ($queue.Count -gt 0 -and $running.Count -lt $Parallel) {
        $n = $queue.Dequeue(); $dir = Join-Path $OutDir $n
        Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $dir | Out-Null
        $a = @('-setCwd', "`"$Daten`"", '-mod', "`"$Mod`"", '-mute', '-ignoreReplaySyncErrors', '-win', '-xres', 1280, '-yres', 720, '-noFPSLimit',
               '-replay', "pruefluecken\$n.rep", '-captureFrames', $ends[$n], '-captureDir', $dir)
        $running[$n] = @{ P = (Start-Process -FilePath (Join-Path $GameDir $Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru `
            -RedirectStandardOutput (Join-Path $OutDir "$n.out.txt") -RedirectStandardError (Join-Path $OutDir "$n.err.txt")); T = Get-Date }
    }
    foreach ($n in @($running.Keys)) {
        $g = $running[$n]
        if ($g.P.HasExited -or ((Get-Date) - $g.T).TotalMinutes -gt 30) {
            if (-not $g.P.HasExited) { Stop-Process -Id $g.P.Id -Force; $tag = 'ZEITUEBERSCHREITUNG' } else { $tag = "Ende-Code $($g.P.ExitCode)" }
            $lines = @(Get-Content (Join-Path $OutDir "$n.out.txt") -ErrorAction SilentlyContinue | Where-Object { $_ -match 'Mismatch' })
            $first = if ($lines.Count) { $lines[0] } else { 'kein Mismatch' }
            "{0}: {1}, Mismatch-Zeilen {2}, erste: {3}, {4:N0} s" -f $n, $tag, $lines.Count, $first, ((Get-Date) - $g.T).TotalSeconds
            $running.Remove($n)
        }
    }
    Start-Sleep -Milliseconds 500
}
"Dauer gesamt: {0:N0} s" -f ((Get-Date) - $start).TotalSeconds
