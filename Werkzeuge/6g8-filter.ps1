# 6g8: Bildschirmfilter per filter-test.patch erzwungen, DX8-Test-exe gegen DX11-exe (multi-check, streng).
#   powershell -File 6g8-filter.ps1 -Name f8 -Out D:\ZH-Messung\6g8\filter1
param([string] $Name = 'f8', [string] $Out = 'D:\ZH-Messung\6g8\filter',
      [string[]] $Cases = @('1/1', '1/2', '2/6', '2/7', '2/12', '2/14', '3/4', '3/5'), [int] $MaxParallel = 12)
$ErrorActionPreference = 'Stop'
$env:ZH_TEST_NO_EFFECTS = '1'; $env:ZH_TEST_NO_NV_DXT1 = '1'
$runs = 'pruefluecken\messung1.rep=900,3600', 'pruefluecken\messung-wasser.rep=3000'
foreach ($c in $Cases) {
    $f, $m = $c.Split('/')
    $env:ZH_TEST_FILTER = $f; $env:ZH_TEST_FILTER_MODE = $m
    $o = Join-Path $Out "f$f-m$m"; New-Item -ItemType Directory -Force $o | Out-Null
    $env:ZH_D3D11_LOG = Join-Path $o 'd3d11.log'
    "=== Filter $c"
    & 'D:\ZH-Messung\wt-dx11\scripts\renderer\multi-check.ps1' -Runs $runs -GameDir 'D:\ZH-Engine-Test' -BaseExe "generalszh-$Name-dx8.exe" `
      -PortExe "generalszh-$Name-dx11.exe" -OutDir $o -MaxParallel $MaxParallel
}
