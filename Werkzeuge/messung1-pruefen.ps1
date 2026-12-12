# Prueft das zuletzt gespielte Replay ("Letztes Replay", 00000000.rep): DX8- und DX11-exe je zweimal
# -headless -replay OHNE -ignoreReplaySyncErrors. Gut = kein "CRC Mismatch", Exit 0, bis zum Ende gespielt
# (dann stimmt jede Pruefsumme mit der Aufnahme; ausgegeben werden sie nur bei einem Mismatch).
# Legt es als Replays\pruefluecken\messung1-neu.rep ab (das alte messung1.rep bleibt). Ergebnis auch in messung1-pruefen.txt.
param([string] $Quelle = '00000000.rep', [string] $Ziel = 'messung1-neu', [string[]] $Extra = @())
$ErrorActionPreference = 'Stop'
$game = 'D:\ZH-Engine-Test'
$rep = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data\Replays'
$src = Join-Path $rep $Quelle
$dst = Join-Path $rep "pruefluecken\$Ziel.rep"
$log = Join-Path $game 'messung1-pruefen.txt'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { Write-Host 'Es laeuft noch ein Spiel. Erst beenden.'; exit 1 }
if (-not (Test-Path $src)) { Write-Host "Kein letztes Replay gefunden ($src)."; exit 1 }
$age = (Get-Date) - (Get-Item $src).LastWriteTime
Write-Host ("Letztes Replay: {0:N0} KB, vor {1:N0} Minuten gespeichert." -f ((Get-Item $src).Length / 1KB), $age.TotalMinutes)
Copy-Item $src $dst -Force
$runs = @()
foreach ($exe in 'generalszh-messung-dx8.exe', 'generalszh-messung-dx11.exe') {
    foreach ($i in 1, 2) {
        $out = Join-Path $env:TEMP "messung1-$exe-$i.txt"
        $p = Start-Process -FilePath (Join-Path $game $exe) -ArgumentList (@('-headless', '-replay', "pruefluecken/$Ziel.rep") + $Extra) `
             -WorkingDirectory $game -RedirectStandardOutput $out -PassThru -WindowStyle Hidden
        $null = $p.Handle  # sonst kein ExitCode (PowerShell 5)
        $runs += [pscustomobject]@{ Exe = $exe; I = $i; P = $p; Out = $out }
    }
}
Write-Host 'Spiele das Replay 4-mal ohne Grafik ab (dauert einige Minuten) ...'
$runs | ForEach-Object { $_.P.WaitForExit() }
$keys = @(); $ok = $true; $lines = @()
foreach ($r in $runs) {
    $t = Get-Content $r.Out
    $crc = @($t | Select-String -Pattern 'InGame:[0-9A-F]*' -AllMatches | ForEach-Object { $_.Matches.Value })
    $key = (Get-FileHash -InputStream ([IO.MemoryStream]::new([Text.Encoding]::ASCII.GetBytes(($crc -join "`n"))))).Hash.Substring(0, 8)
    $mm = @($t | Select-String 'CRC Mismatch').Count
    $time = ($t | Select-String 'Game Time: \S+' | Select-Object -Last 1).Matches.Value
    $lines += "$($r.Exe) Lauf $($r.I): Exit $($r.P.ExitCode), Mismatch $mm, Pruefsummen $($crc.Count), Schluessel $key, $time"
    # Die Pruefsummen gibt das Spiel nur bei einem Mismatch aus; gut ist: Exit 0, kein Mismatch, bis zum Ende gespielt.
    $done = $time -match 'Game Time: (\S+)/(\S+)' -and $Matches[1] -eq $Matches[2]
    if ($r.P.ExitCode -ne 0 -or $mm -gt 0 -or -not $done) { $ok = $false }
    $keys += $key
}
$lines += $(if ($ok) { "GUT: Replay ist sauber, abgelegt als $dst" } else { 'NICHT GUT: bitte dem Kollegen melden (Datei messung1-pruefen.txt).' })
$lines | Set-Content $log -Encoding utf8
$lines | ForEach-Object { Write-Host $_ }
