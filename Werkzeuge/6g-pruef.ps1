# 6g-Pruefung (Kollege): Test-DX8-exe (effekte_aus --keep, DXT1-Test-Patch) gegen DX11-exe,
# 9 Pruef-Replays, 70 Bilder, wie in der Uebergabe "So geht ein Teilschritt".
#   powershell -File 6g-pruef.ps1 -OutDir D:\ZH-Messung\6g4\lauf1
param([string] $OutDir = 'D:\ZH-Messung\6g\lauf',
      [string] $BaseExe = 'generalszh-6g-dx8.exe',
      [string] $PortExe = 'generalszh-6g-dx11.exe',
      [int] $MaxParallel = 12)
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laufen noch Spiele.' }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$env:ZH_TEST_NO_EFFECTS = '1'
$env:ZH_TEST_NO_NV_DXT1 = '1'
$env:ZH_D3D11_LOG = Join-Path $OutDir 'd3d11.log'
$runs = 'pruefluecken\messung1.rep=300,900,1800,3600,5400,7200,9000', 'pruefluecken\messung-wasser.rep=600,1200,1800,2400,3000,3600,4200,4800',
  'pruefluecken\bitter-winter.rep=300,900,1200,1800,2100', 'pruefluecken\blitze.rep=576,1358,2136,6340,7000,8000',
  'pruefluecken\emp-patriot.rep=3600,3750,5850,6000,6750,7050,7800', 'pruefluecken\lights-out.rep=300,2100,2400,4200,5400,5700,6000',
  'pruefluecken\tournament-city.rep=2100,3300,5100,5260,5400,6900,9900,10200,11400,12600,13500',
  'pruefluecken\wellen.rep=60,80,100,120,140,160', 'pruefluecken\winding-river.rep=600,900,1500,2100,2400'
& 'D:\ZH-Messung\wt-dx11\scripts\renderer\multi-check.ps1' -Runs $runs -GameDir 'D:\ZH-Engine-Test' -BaseExe $BaseExe `
  -PortExe $PortExe -OutDir $OutDir -MaxParallel $MaxParallel

