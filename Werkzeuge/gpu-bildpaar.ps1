# Bildvergleich alt gegen neu, ein Spiel nach dem anderen (Release-Daten per -mod).
#   powershell -File gpu-bildpaar.ps1 -Alt generalszh-gpu-alt.exe -Neu generalszh-gpu-neu.exe -OutDir D:\ZH-Messung\gpu-bild
param([string] $Alt, [string] $Neu, [string] $OutDir,
      [string] $ExeDir = 'D:\ZH-Engine-Test-x64-3b',
      [string] $Daten = 'C:\Users\leonh\Desktop\game', [string] $Mod = 'D:\ZH-Messung\release-7d939391b',
      [string[]] $Runs = @('messung1=300,900,1800,3600', 'tournament-city=2100,5100,9900,12600'),
      [string[]] $AltExtra = @(), [string[]] $NeuExtra = @())
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laeuft schon ein Spiel.' }
$opt = 'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data'
$vorher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
$id = 'C:\Users\leonh\ZH-Engine\build\win32\Core\Release\imagediff.exe'
$gleich = 0; $alle = 0
foreach ($run in $Runs) {
    $name, $frames = $run.Split('=')
    foreach ($seite in @(@('alt', $Alt), @('neu', $Neu))) {
        $dir = Join-Path $OutDir "$name\$($seite[0])"
        Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $dir | Out-Null
        $a = @('-setCwd', "`"$Daten`"", '-mod', "`"$Mod`"", '-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
               '-replay', "pruefluecken\$name.rep", '-ignoreReplaySyncErrors', '-captureFrames', $frames, '-captureDir', $dir)
        $a += $(if ($seite[0] -eq 'alt') { $AltExtra } else { $NeuExtra })
        $t = Get-Date
        $p = Start-Process -FilePath (Join-Path $ExeDir $seite[1]) -ArgumentList $a -WorkingDirectory $ExeDir -PassThru
        if (-not $p.WaitForExit(1800000)) { Stop-Process -Id $p.Id -Force; "$name $($seite[0]): ZEITUEBERSCHREITUNG" }
        "{0} {1}: {2:N0} s" -f $name, $seite[0], ((Get-Date) - $t).TotalSeconds
    }
    foreach ($f in $frames.Split(',')) {
        $file = 'frame_{0:D6}.bmp' -f [int]$f
        $a = Join-Path $OutDir "$name\alt\$file"; $b = Join-Path $OutDir "$name\neu\$file"
        $alle++
        if (-not ((Test-Path $a) -and (Test-Path $b))) { "$name $f FEHLT"; continue }
        $r = (& $id $a $b --tolerance 0 --max-bad-percent 0 2>&1) -join ' '
        $ok = ($LASTEXITCODE -eq 0) -and ($r -match 'bad=0 ')
        if ($ok) { $gleich++ }
        '{0} {1} {2} {3}' -f $name, $f, [regex]::Match($r, 'bad=\d+ \([0-9.]+%\)').Value, $(if ($ok) { 'MATCH' } else { 'ANDERS' })
    }
}
$nachher = Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }
"pixelgleich: $gleich von $alle; Optionen unveraendert=$((Compare-Object $vorher $nachher) -eq $null)"
