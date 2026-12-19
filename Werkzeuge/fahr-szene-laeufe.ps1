# Pruefszene Fahr-KI (Kollege 2026-12-16): je exe und Karte ein Lauf mit ZH_FAHR_SZENE/ZH_FAHR_CSV/ZH_FAHR_KARTE
# (fahr-mess-apply.py + fahr-szene-apply.py). Hoechstens -Parallel gleichzeitig, nach 15 min Abbruch.
#   powershell -ExecutionPolicy Bypass -File fahr-szene-laeufe.ps1 -Ausgabe <ordner> -Exes 'alt=generalszh-szene-alt.exe','neu=...' [-Abwehr] [-Fenster]
param([Parameter(Mandatory)] [string] $Ausgabe, [Parameter(Mandatory)] [string[]] $Exes, [switch] $Abwehr, [switch] $Stau, [switch] $KeinPark, [switch] $Fenster, [int] $Parallel = 4,
      [string[]] $Karten = @('Winding River', 'Tournament City', 'Tournament Desert', 'Tournament Lake'),
      [string] $Dir = 'D:\ZH-Engine-Test-x64-3b', [string] $Daten = 'C:\Users\leonh\Desktop\game', [string] $Mod = 'D:\ZH-Messung\3b\fx-mod-geb3')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laufen Spiele.' }
New-Item -ItemType Directory -Force $Ausgabe | Out-Null
$liste = foreach ($e in $Exes) { $tag, $exe = $e.Split('='); foreach ($k in $Karten) { [pscustomobject]@{ Tag = $tag; Exe = $exe; Karte = $k } } }
$laufend = @()
foreach ($l in $liste) {
    while (@($laufend | Where-Object { -not $_.P.HasExited }).Count -ge $Parallel) {
        foreach ($r in @($laufend | Where-Object { -not $_.P.HasExited -and ((Get-Date) - $_.Start).TotalMinutes -gt 15 })) { Stop-Process -Id $r.P.Id -Force }
        Start-Sleep -Milliseconds 500
    }
    $name = "$($l.Tag)-$($l.Karte -replace ' ','_')"
    $env:ZH_FAHR_SZENE = Join-Path $Ausgabe "$name.csv"; $env:ZH_FAHR_CSV = Join-Path $Ausgabe "$name-mess.csv"
    $env:ZH_FAHR_KARTE = "Maps\$($l.Karte)\$($l.Karte).map"
    $env:ZH_FAHR_SPUR = Join-Path $Ausgabe "$name-spur.txt"
    if ($KeinPark) { $env:ZH_FAHR_KEINPARK = '1' } else { Remove-Item Env:ZH_FAHR_KEINPARK -ErrorAction SilentlyContinue }
    if ($Stau) { $env:ZH_FAHR_STAU = '1' } else { Remove-Item Env:ZH_FAHR_STAU -ErrorAction SilentlyContinue }
    if ($Abwehr) { $env:ZH_FAHR_ABWEHR = '1' } else { Remove-Item Env:ZH_FAHR_ABWEHR -ErrorAction SilentlyContinue }
    $a = @('-setCwd', "`"$Daten`"", '-mod', "`"$Mod`"", '-mute', '-noFPSLimit')
    if ($Fenster) { $a += @('-win', '-xres', 1280, '-yres', 720) } else { $a += '-headless' }
    $p = Start-Process -FilePath (Join-Path $Dir $l.Exe) -ArgumentList $a -WorkingDirectory $Dir -PassThru -WindowStyle Hidden
    $laufend += [pscustomobject]@{ Name = $name; P = $p; Start = Get-Date }
}
while (@($laufend | Where-Object { -not $_.P.HasExited }).Count -gt 0) {
    foreach ($r in @($laufend | Where-Object { -not $_.P.HasExited -and ((Get-Date) - $_.Start).TotalMinutes -gt 15 })) { Stop-Process -Id $r.P.Id -Force; "ABBRUCH $($r.Name)" }
    Start-Sleep -Milliseconds 500
}
Remove-Item Env:ZH_FAHR_SZENE, Env:ZH_FAHR_SPUR, Env:ZH_FAHR_CSV, Env:ZH_FAHR_KARTE, Env:ZH_FAHR_ABWEHR, Env:ZH_FAHR_STAU, Env:ZH_FAHR_KEINPARK -ErrorAction SilentlyContinue
foreach ($r in $laufend) { "$($r.Name): {0:N0} s" -f ($r.P.ExitTime - $r.Start).TotalSeconds }
