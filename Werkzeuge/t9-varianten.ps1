# t9-varianten.ps1 (Weg Schritt 9): dx8-dx11-compare.ps1 einmal je Test-Variante, Umgebungsvariablen je Variante.
# Exes mit mapper-zwang-test.py und decal-zwang-test.py gebaut (generalszh-t9-dx8.exe / -dx11.exe im Testordner).
#   powershell -File t9-varianten.ps1 [-Only rotate,sine] [-Runs 'pruefluecken\messung1.rep=300,1800,3600']
param(
    [string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
    [string] $Engine = 'C:\Users\tanki\Desktop\ZH-Engine',
    [string[]] $Only,
    [string[]] $Runs = @('pruefluecken\messung1.rep=300,1800,3600'),
    [string] $Dx8Exe = 'generalszh-t9-dx8.exe',
    [string] $Dx11Exe = 'generalszh-t9-dx11.exe',
    [string] $OutRoot = 'C:\Users\tanki\ZH-Engine-Test\t9'
)
New-Item -ItemType Directory -Force $OutRoot | Out-Null
$v = [ordered]@{
    'ohne'       = @{}
    'cheapenv'   = @{ ZH_TEST_MAPPER0 = '2' }
    'screen'     = @{ ZH_TEST_MAPPER0 = '3'; ZH_TEST_MAPPER0_ARGS = 'UScale=1|VScale=1' }
    'scale'      = @{ ZH_TEST_MAPPER0 = '6'; ZH_TEST_MAPPER0_ARGS = 'UScale=2|VScale=0.5' }
    'grid'       = @{ ZH_TEST_MAPPER0 = '7'; ZH_TEST_MAPPER0_ARGS = 'FPS=4|Log2Width=1' }
    'rotate'     = @{ ZH_TEST_MAPPER0 = '8'; ZH_TEST_MAPPER0_ARGS = 'Speed=0.25|UCenter=0.5|VCenter=0.5' }
    'sine'       = @{ ZH_TEST_MAPPER0 = '9'; ZH_TEST_MAPPER0_ARGS = 'UAmp=0.2|UFreq=0.5|VAmp=0.1|VFreq=0.3' }
    'step'       = @{ ZH_TEST_MAPPER0 = 'A'; ZH_TEST_MAPPER0_ARGS = 'UStep=0.25|VStep=0.125|SPS=2' }
    'zigzag'     = @{ ZH_TEST_MAPPER0 = 'B'; ZH_TEST_MAPPER0_ARGS = 'UPerSec=0.3|VPerSec=0.2|Period=2' }
    'wsclassic'  = @{ ZH_TEST_MAPPER0 = 'C' }
    'wsenv'      = @{ ZH_TEST_MAPPER0 = 'D' }
    'gridclassic'= @{ ZH_TEST_MAPPER0 = 'E'; ZH_TEST_MAPPER0_ARGS = 'FPS=4|Log2Width=1' }
    'gridenv'    = @{ ZH_TEST_MAPPER0 = 'F'; ZH_TEST_MAPPER0_ARGS = 'FPS=4|Log2Width=1' }
    'random'     = @{ ZH_TEST_MAPPER0 = '10'; ZH_TEST_MAPPER0_ARGS = 'FPS=4' }
    'edge'       = @{ ZH_TEST_MAPPER0 = '11'; ZH_TEST_MAPPER0_ARGS = 'VPerSec=0.2|VStart=0.1' }
    'bumpenv'    = @{ ZH_TEST_MAPPER0 = '12'; ZH_TEST_MAPPER0_ARGS = 'BumpRotation=0.1|BumpScale=0.5' }
    'gridwscl'   = @{ ZH_TEST_MAPPER0 = '13'; ZH_TEST_MAPPER0_ARGS = 'FPS=4|Log2Width=1' }
    'gridwsenv'  = @{ ZH_TEST_MAPPER0 = '14'; ZH_TEST_MAPPER0_ARGS = 'FPS=4|Log2Width=1' }
    'decal'      = @{ ZH_TEST_DECAL = 'exmask_g.tga' }
    'decal15'    = @{ ZH_TEST_DECAL = 'exmask_g.tga'; ZH_TEST_DECAL_MAXR = '15' }
}
$all = 'ZH_TEST_MAPPER0','ZH_TEST_MAPPER0_ARGS','ZH_TEST_DECAL','ZH_TEST_DECAL_MAXR'
foreach ($name in $v.Keys) {
    if ($Only -and $Only -notcontains $name) { continue }
    foreach ($k in $all) { Remove-Item "env:$k" -ErrorAction SilentlyContinue }
    foreach ($k in $v[$name].Keys) { Set-Item "env:$k" $v[$name][$k] }
    $out = Join-Path $OutRoot $name
    & (Join-Path $Engine 'scripts\renderer\dx8-dx11-compare.ps1') -GameDir $GameDir -Dx8Exe $Dx8Exe `
        -Dx11Exe $Dx11Exe -Runs $Runs -OutDir $out -MaxParallel 4 *> (Join-Path $OutRoot "$name.txt")
    "$name fertig, exit $LASTEXITCODE"
}
foreach ($k in $all) { Remove-Item "env:$k" -ErrorAction SilentlyContinue }
