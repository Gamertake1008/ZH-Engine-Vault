# Wiederholt ein Replay mehrfach mit einer exe und vergleicht alle Bilder streng mit dem ersten Lauf (Wettlauf-Suche).
param([string] $Exe = 'generalszh-pmk1.exe', [string] $Replay = 'emp-patriot', [string] $Frames = '7050', [int] $Laeufe = 5,
      [string[]] $Extra = @(), [string] $OutDir = 'D:\ZH-Messung\pmk-wdh')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laeuft schon ein Spiel.' }
$opt = 'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data'
$vorher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
$id = 'C:\Users\leonh\ZH-Engine\build\win32\Core\Release\imagediff.exe'
for ($i = 1; $i -le $Laeufe; $i++) {
    $dir = Join-Path $OutDir "$Replay\$i"
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $dir | Out-Null
    $a = @('-setCwd', '"C:\Users\leonh\Desktop\game"', '-mod', '"D:\ZH-Messung\release-ae9416446"', '-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
           '-replay', "pruefluecken\$Replay.rep", '-ignoreReplaySyncErrors', '-captureFrames', $Frames, '-captureDir', $dir) + $Extra
    $p = Start-Process -FilePath (Join-Path 'D:\ZH-Engine-Test-x64-3b' $Exe) -ArgumentList $a -WorkingDirectory 'D:\ZH-Engine-Test-x64-3b' -PassThru
    if (-not $p.WaitForExit(1800000)) { Stop-Process -Id $p.Id -Force; "Lauf $i ZEITUEBERSCHREITUNG" }
    if ($i -gt 1) {
        foreach ($f in $Frames.Split(',')) {
            $file = 'frame_{0:D6}.bmp' -f [int]$f
            $r = (& $id (Join-Path $OutDir "$Replay\1\$file") (Join-Path $dir $file) --tolerance 0 --max-bad-percent 0 2>&1) -join ' '
            "Lauf $i Bild $f gegen Lauf 1: $([regex]::Match($r, 'bad=\d+ \([0-9.]+%\)').Value)"
        }
    }
}
$nachher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
"Optionen unveraendert=$((Compare-Object $vorher $nachher) -eq $null)"
