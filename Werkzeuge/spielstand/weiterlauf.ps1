# Weiterlauf-Test: Laeuft ein geladenes Spiel genau wie das gespeicherte weiter?
# R = im Replay bei Frame M gespeichert, A = im Replay bei Frame N gespeichert (N < M),
# W = A geladen, bis Frame M weitergespielt und gespeichert. Danach savediff.py R-W.
# Zwischen N und M darf im Replay kein Spieler einen Befehl geben (das geladene Spiel bekommt keine);
# befehlsfreie Abschnitte zeigt repcmds.py. Braucht eine exe mit dem Test-Patch savetest.py.
# Einstellungen und FALLE wie in rundweg.ps1 (kein anderes Spiel daneben).
#   & weiterlauf.ps1 -Exe generalszh-savetest.exe -Replay blitze -Frame 3100 -Later 4300 -Prefix wb
param([string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
      [string] $Exe = 'generalszh-savetest.exe',
      [string] $Replay = 'messung1',
      [int] $Frame = 600,
      [string] $Prefix = 'wl',
      [int] $Later = 1200)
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


$names = @('a', 'r', 'w') | ForEach-Object { "$Prefix-$_.sav" }
$names | ForEach-Object { Remove-Item (Join-Path $saveDir $_) -ErrorAction SilentlyContinue }
try {
    foreach ($s in @(@($Frame, $names[0]), @($Later, $names[1]))) {
        Clear-TestEnv
        $env:ZH_TEST_SAVE_AT = "$($s[0])"; $env:ZH_TEST_SAVE_NAME = $s[1]
        Start-Game ($common + @('-replay', "pruefluecken\$Replay.rep"))
    }
    Clear-TestEnv
    if (Test-Path $optReplay) { Copy-Item $opt $optBak; Copy-Item -Force $optReplay $opt }
    $src = Join-Path $saveDir $names[0]
    if (-not (Test-Path $src)) { throw "fehlt: $src" }
    $env:ZH_TEST_SAVE_AT = "$Later"; $env:ZH_TEST_SAVE_NAME = $names[2]
    Start-Game ($common + @('-loadsave', "`"$src`""))
} finally { Clear-TestEnv; Restore-Options }
"== {0} gegen {1}" -f $names[1], $names[2]
& python $diff (Join-Path $saveDir $names[1]) (Join-Path $saveDir $names[2])
