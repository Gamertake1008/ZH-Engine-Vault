# flacker-zaehlen.ps1
# Zaehlt, wie oft dieselbe Aufnahme anders ausfaellt: N Laeufe, hoechstens MaxParallel gleichzeitig.
# Auswerten: Bilder der Laeufe nach Inhalt gruppieren (gleiche Bilder = gleicher Hash).
#   .\flacker-zaehlen.ps1 -Exe generalszh.exe -Replay 'pruefluecken\lights-out.rep' -Frames 300 -Out D:\flacker\lights-out -N 96
param([string]$Exe, [string]$Replay, [string]$Frames, [string]$Out, [int]$N = 24, [int]$MaxParallel = 12,
      [string]$GameDir = 'C:\Users\tanki\ZH-Engine-Test')
Remove-Item -Recurse -Force $Out -ErrorAction SilentlyContinue
$run = @()
foreach ($i in 1..$N) {
    while (@($run | Where-Object { -not $_.HasExited }).Count -ge $MaxParallel) { Start-Sleep -Milliseconds 500 }
    $d = Join-Path $Out ('lauf{0:D2}' -f $i); New-Item -ItemType Directory -Force $d | Out-Null
    $run += Start-Process (Join-Path $GameDir $Exe) -ArgumentList @('-win','-xres',1280,'-yres',720,'-noaudio','-nomusic','-noFPSLimit','-replay',$Replay,'-captureFrames',$Frames,'-captureDir',$d) -WorkingDirectory $GameDir -PassThru
}
$run | ForEach-Object { $_.WaitForExit() }
