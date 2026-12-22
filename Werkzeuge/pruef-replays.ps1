# Prueft die Logik einer exe mit den 10 Pruef-Replays (Plan/64-Bit.md, "Logik x64"):
# jedes Replay -headless -replay ... -ignoreReplaySyncErrors, Schluessel = erste 8 Hex-Ziffern des SHA-256 ueber
# alle "InGame:"-Kennzahlen (wie messung1-pruefen.ps1). Gut = Exit 0, bis zum Ende gespielt, Schluessel = Referenz.
# Die Replays muessen in <Dokumente>\Command and Conquer Generals Zero Hour Data\Replays\pruefluecken liegen.
#   pruef-replays.ps1 -Exe <generalszh.exe> -Daten <Spielordner mit den Original-Daten> [-Parallel 4] [-Ausgabe <ordner>] [-Mod <ordner>]
# -Mod <ordner>: laedt die .big dieses Ordners zusaetzlich (wie der Launcher, z. B. JudgementDaten.big).
param([Parameter(Mandatory)] [string] $Exe, [Parameter(Mandatory)] [string] $Daten, [int] $Parallel = 4, [string] $Ausgabe = $env:TEMP, [string] $Mod = '')
$ErrorActionPreference = 'Stop'
$null = New-Item -ItemType Directory -Force $Ausgabe
# Referenz je PC (die Kennzahlen haengen an den Spieldaten; Ursache des Unterschieds nicht geklaert, vermutlich
# deutsche gegen englische Daten). Gemessen mit -Daten = Spielordner des Judgement-Launchers (englische Steam-Daten).
#   Haupt-PC 2026-12-15: dx11 422f0ab57 (vor dem Merge) x86 = dx11 2aaed0846 (nach x64 + logik-3) x86 = x64, 10/10 gleich.
#   Kollege (Plan/64-Bit.md): messung1 39d8993d, messung-wasser b85c762e, bitter-winter 0faf1d16 ... (anderer Spielordner)
#   Seit Build 70 (7c81d2546, x64, ohne -Mod) gelten neue Spielregeln und die Schluessel unten; gleich bei 2de02799a
#   (kollege/gla-panzer) 3e11864f7 und 24afc9b2d (haupt/mercer), Haupt-PC 2026-12-23. Davor (dx11, gemessen bis 2aaed0846) galten:
#   messung1 9a4a180f, bitter-winter b196b50a, blitze caf9fe4c, emp-patriot 6a46e9dc, lights-out 6f9b3528,
#   tournament-city c5f4484a, textur-schatten 0f847018, acht-farben-2 167a8541 (messung-wasser, winding-river gleich)
$referenz = [ordered]@{
    'messung1' = '43e6e752'; 'messung-wasser' = 'ef7dea52'; 'bitter-winter' = '070df0a9'; 'blitze' = 'e5907d42'
    'emp-patriot' = '0d58979d'; 'lights-out' = 'd91c6ce4'; 'tournament-city' = 'd1a71b80'; 'winding-river' = '253d0805'
    'textur-schatten' = '6ee4050e'; 'acht-farben-2' = 'be3ef10e'
}
$exeDir = Split-Path -Parent (Resolve-Path $Exe)
$offen = [System.Collections.Queue]::new(@($referenz.Keys))
$laufend = @(); $fertig = @()
$t0 = Get-Date
while ($offen.Count -gt 0 -or $laufend.Count -gt 0) {
    while ($offen.Count -gt 0 -and $laufend.Count -lt $Parallel) {
        $name = $offen.Dequeue()
        $out = Join-Path $Ausgabe "pruef-$name.txt"
        $argumente = @('-setCwd', "`"$Daten`"", '-headless', '-replay', "pruefluecken/$name.rep", '-ignoreReplaySyncErrors')
        if ($Mod) { $argumente += @('-mod', "`"$Mod`"") }
        $p = Start-Process -FilePath $Exe -ArgumentList $argumente `
             -WorkingDirectory $exeDir -RedirectStandardOutput $out -PassThru -WindowStyle Hidden
        $null = $p.Handle
        $laufend += [pscustomobject]@{ Name = $name; P = $p; Out = $out; Start = Get-Date }
    }
    Start-Sleep -Milliseconds 500
    foreach ($r in @($laufend | Where-Object { $_.P.HasExited })) {
        $t = Get-Content $r.Out
        $crc = @($t | Select-String -Pattern 'InGame:[0-9A-F]*' -AllMatches | ForEach-Object { $_.Matches.Value })
        $key = (Get-FileHash -InputStream ([IO.MemoryStream]::new([Text.Encoding]::ASCII.GetBytes(($crc -join "`n"))))).Hash.Substring(0, 8).ToLower()
        $time = ($t | Select-String 'Game Time: \S+' | Select-Object -Last 1).Matches.Value
        $done = $time -match 'Game Time: (\S+)/(\S+)' -and $Matches[1] -eq $Matches[2]
        $gut = $r.P.ExitCode -eq 0 -and ($done -or $r.Name -eq 'acht-farben-2') -and $key -eq $referenz[$r.Name]
        $fertig += [pscustomobject]@{ Replay = $r.Name; Exit = $r.P.ExitCode; Pruefsummen = $crc.Count; Schluessel = $key; Referenz = $referenz[$r.Name]; Ende = $done; Sekunden = [int]((Get-Date) - $r.Start).TotalSeconds; Gut = $gut }
        $laufend = @($laufend | Where-Object { $_ -ne $r })
    }
    # Nie haengen lassen: nach 30 Minuten je Replay abbrechen.
    foreach ($r in @($laufend | Where-Object { ((Get-Date) - $_.Start).TotalMinutes -gt 30 })) { Stop-Process -Id $r.P.Id -Force }
}
$fertig | Format-Table -AutoSize | Out-String -Width 200
$gutZahl = @($fertig | Where-Object Gut).Count
"{0} von {1} gut, {2:N0} s" -f $gutZahl, $fertig.Count, ((Get-Date) - $t0).TotalSeconds
