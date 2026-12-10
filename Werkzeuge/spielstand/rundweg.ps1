# Spielstand-Rundweg: A = im Replay bei Frame N gespeichert, B = A geladen und sofort gespeichert,
# C = B geladen und sofort gespeichert. Danach savediff.py A-B und B-C.
# Braucht eine exe mit dem Test-Patch savetest.py (nur lokal bauen, nie committen).
# Einstellungen: -replay laeuft immer als Instanz 2 und liest Options_Instance02.ini, -loadsave liest
# Options.ini. Andere Detailstufen geben andere Zeichenmodule (Drawable filtert nach Game-LOD). Darum legt
# das Skript fuer die Lade-Laeufe Options_Instance02.ini ueber Options.ini und stellt Options.ini danach
# wieder her (Sicherung Options.ini.rundweg; liegt sie beim Start noch da, wird erst sie zurueckgelegt).
# FALLE: Kein anderes Spiel darf gleichzeitig laufen. Jedes Spiel loescht beim Beenden alle .map im
# Speicherordner (~GameStateMap), auch die gerade geladene Karte -> Speichern bricht mit Code 7 ab.
#   & rundweg.ps1 -Exe generalszh-savetest.exe -Replay messung1 -Frame 600 -Prefix m1
param([string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
      [string] $Exe = 'generalszh-savetest.exe',
      [string] $Replay = 'messung1',
      [int] $Frame = 600,
      [string] $Prefix = 'rw',
      [int] $Loads = 2)
$ErrorActionPreference = 'Stop'
if (Get-Process | Where-Object { $_.ProcessName -like 'generalszh*' }) { throw 'Es laeuft schon ein Spiel (siehe FALLE oben).' }
$dataDir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data'
$saveDir = Join-Path $dataDir 'Save'
$opt = Join-Path $dataDir 'Options.ini'; $optReplay = Join-Path $dataDir 'Options_Instance02.ini'; $optBak = "$opt.rundweg"
function Restore-Options { if (Test-Path $optBak) { Move-Item -Force $optBak $opt } }
Restore-Options
$diff = Join-Path $PSScriptRoot 'savediff.py'
$common = @('-mute', '-win', '-xres', 1280, '-yres', 720, '-noFPSLimit')

function Start-Game([string[]] $a) {
    $p = Start-Process -FilePath (Join-Path $GameDir $Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
    if (-not $p.WaitForExit(30 * 60 * 1000)) { Stop-Process -Id $p.Id -Force; throw "Zeitueberschreitung: $a" }
}
function Clear-TestEnv { foreach ($v in 'ZH_TEST_SAVE_AT', 'ZH_TEST_SAVE_NAME', 'ZH_TEST_SAVE_AFTER_LOAD') { Remove-Item "Env:$v" -ErrorAction SilentlyContinue } }

$names = @('a', 'b', 'c', 'd', 'e', 'f')[0..$Loads] | ForEach-Object { "$Prefix-$_.sav" }
$names | ForEach-Object { Remove-Item (Join-Path $saveDir $_) -ErrorAction SilentlyContinue }
try {
    Clear-TestEnv
    $env:ZH_TEST_SAVE_AT = "$Frame"; $env:ZH_TEST_SAVE_NAME = $names[0]
    Start-Game ($common + @('-replay', "pruefluecken\$Replay.rep"))
    Clear-TestEnv
    if (Test-Path $optReplay) { Copy-Item $opt $optBak; Copy-Item -Force $optReplay $opt }
    for ($i = 1; $i -le $Loads; $i++) {
        $src = Join-Path $saveDir $names[$i - 1]
        if (-not (Test-Path $src)) { throw "fehlt: $src" }
        $env:ZH_TEST_SAVE_AFTER_LOAD = $names[$i]
        Start-Game ($common + @('-loadsave', "`"$src`""))
        Clear-TestEnv
    }
} finally { Clear-TestEnv; Restore-Options }
for ($i = 1; $i -le $Loads; $i++) {
    "== {0} gegen {1}" -f $names[$i - 1], $names[$i]
    & python $diff (Join-Path $saveDir $names[$i - 1]) (Join-Path $saveDir $names[$i])
}
