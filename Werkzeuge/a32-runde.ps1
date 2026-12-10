# Aufgabe 32: eine Runde = N gleichzeitige Laeufe derselben exe auf demselben Replay, je eigener Ordner
# und eigenes RHI-Protokoll (ZH_RHI_HASH_LOG, nur in der Hash-exe). Danach Bildzeiten (Aufnahme) je Lauf.
#   powershell -File a32-runde.ps1 -Exe generalszh-a32-hash-dx11.exe -Out D:\ZH-Messung\a32\hash\r1
param([string] $Exe, [string] $Out, [int] $N = 12,
      [string] $Replay = 'pruefluecken\lights-out.rep', [string] $Frames = '300,2100,2400,4200,5700', [int] $StaggerMs = 0)
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laufen noch Spiele.' }
$env:ZH_TEST_NO_EFFECTS = '1'
$env:ZH_TEST_NO_NV_DXT1 = '1'
Remove-Item -Recurse -Force $Out -ErrorAction SilentlyContinue
$procs = @()
$start = Get-Date
foreach ($i in 1..$N) {
    $dir = Join-Path $Out "l$i"
    New-Item -ItemType Directory -Force $dir | Out-Null
    $env:ZH_D3D11_LOG = Join-Path $dir 'd3d11.log'
    $env:ZH_RHI_HASH_LOG = Join-Path $dir 'rhi-hash.txt'
    $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit', '-replay', $Replay, '-captureFrames', $Frames, '-captureDir', $dir)
    $procs += Start-Process -FilePath (Join-Path 'D:\ZH-Engine-Test' $Exe) -ArgumentList $a -WorkingDirectory 'D:\ZH-Engine-Test' -PassThru
    if ($StaggerMs -gt 0) { Start-Sleep -Milliseconds $StaggerMs }
}
$procs | Wait-Process -Timeout 1800 -ErrorAction SilentlyContinue
Get-Process generalszh* -ErrorAction SilentlyContinue | Stop-Process -Force -Confirm:$false
$lines = foreach ($i in 1..$N) {
    $dir = Join-Path $Out "l$i"
    $t = Get-ChildItem $dir -Filter *.bmp | Sort-Object Name | ForEach-Object { '{0}={1:N1}s' -f $_.BaseName, ($_.LastWriteTime - $start).TotalSeconds }
    "l$i " + ($t -join ' ')
}
$lines | Set-Content -Encoding utf8 (Join-Path $Out 'zeiten.txt')
"Runde fertig: $Out, Dauer {0:N0} s" -f ((Get-Date) - $start).TotalSeconds
