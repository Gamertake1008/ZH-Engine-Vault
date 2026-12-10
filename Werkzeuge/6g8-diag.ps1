# 6g8: ein Replay mit erzwungenem Bildschirmfilter in DX8- und DX11-Test-exe, je mit eigener Diagnose-Datei.
#   powershell -File 6g8-diag.ps1 -Name mbd -Out D:\ZH-Messung\6g8\mbd -Filter 2 -Mode 6 -Replay messung1 -Frames 900
param([string] $Name, [string] $Out, [int] $Filter, [int] $Mode, [string] $Replay = 'messung1', [string] $Frames = '900')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laufen noch Spiele.' }
$g = 'D:\ZH-Engine-Test'
$env:ZH_TEST_NO_EFFECTS = '1'; $env:ZH_TEST_NO_NV_DXT1 = '1'
$env:ZH_TEST_FILTER = "$Filter"; $env:ZH_TEST_FILTER_MODE = "$Mode"
$p = @()
foreach ($b in 'dx8', 'dx11') {
    $d = Join-Path $Out $b; Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $d | Out-Null
    $env:ZH_MBDIAG = Join-Path $Out "mbstate-$b.txt"; $env:ZH_MBLOG = Join-Path $Out "mblog-$b.txt"; $env:ZH_FSPUR = Join-Path $Out "fspur-$b.txt"
    $env:ZH_D3D11_LOG = Join-Path $Out "d3d11-$b.log"
    $a = @('-mute', '-win', '-xres', 1280, '-yres', 720, '-replay', "pruefluecken\$Replay.rep", '-captureFrames', $Frames, '-captureDir', $d)
    $p += Start-Process -FilePath (Join-Path $g "generalszh-$Name-$b.exe") -ArgumentList $a -WorkingDirectory $g -PassThru
    Start-Sleep -Seconds 3
}
$p | Wait-Process -Timeout 1800
"fertig: $Out"
