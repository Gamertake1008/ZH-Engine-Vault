# Kollege-Kopie: Pfade D:, Testpaar t43, -ignoreReplaySyncErrors (Retail aus).
# t9-msaa.ps1 (Weg Schritt 9, Pruefluecke Kantenglaettung): Replays mit AntiAliasing in den Instanz-Optionsdateien,
# DX8 gegen DX11 mit dx8-dx11-compare.ps1. Ein Replay-Lauf ist eine weitere Instanz und liest Options_InstanceNN.ini
# (NN = 02 bis 01+MaxParallel), nicht Options.ini. Die Dateien werden vorher gesichert und danach per Hash zurueckgeprueft.
#   powershell -File t9-msaa.ps1 -Samples 8 [-Filter 1/1] [-Dx8Exe ..] [-Dx11Exe ..] [-ExtraLines 'UseShadowVolumes = no']
param(
    [int] $Samples = 8,
    [string] $Filter,
    [string] $GameDir = 'D:\ZH-Engine-Test',
    [string] $Engine = 'D:\ZH-Messung\wt-dx11',
    [string] $Dx8Exe = 'generalszh-t43-dx8.exe',
    [string] $Dx11Exe = 'generalszh-t43-dx11.exe',
    [string[]] $Runs = @('pruefluecken\messung1.rep=300,900,1800,3600', 'pruefluecken\messung-wasser.rep=2400,3600',
                         'pruefluecken\lights-out.rep=300,2400'),
    [int] $MaxParallel = 4,
    [string[]] $ExtraLines = @(),
    [string] $Out
)
$ErrorActionPreference = 'Stop'
$data = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data'
$backup = Join-Path $GameDir 't9\options-sicherung'
New-Item -ItemType Directory -Force $backup | Out-Null
$names = 2..(1 + $MaxParallel) | ForEach-Object { 'Options_Instance{0:D2}.ini' -f $_ }
$had = @{}
foreach ($n in $names) {
    $p = Join-Path $data $n
    $had[$n] = Test-Path $p
    if ($had[$n]) { Copy-Item $p (Join-Path $backup $n) -Force }
}
$hashBefore = @{}
foreach ($n in $names) { if ($had[$n]) { $hashBefore[$n] = (Get-FileHash (Join-Path $data $n)).Hash } }
try {
    foreach ($n in $names) {
        $lines = if ($had[$n]) { @(Get-Content (Join-Path $backup $n) | Where-Object { $_ -notmatch '^AntiAliasing' }) } else { @() }
        $lines += "AntiAliasing = $Samples"
        $lines += $ExtraLines
        Set-Content -Path (Join-Path $data $n) -Value $lines -Encoding ascii
    }
    if ($Filter) { $f, $m = $Filter.Split('/'); $env:ZH_TEST_FILTER = $f; $env:ZH_TEST_FILTER_MODE = $m }
    if (-not $Out) { $Out = Join-Path $GameDir ("t9\msaa$Samples" + $(if ($Filter) { '-f' + $Filter.Replace('/', '-') } else { '' })) }
    & (Join-Path $Engine 'scripts\renderer\dx8-dx11-compare.ps1') -GameDir $GameDir -Dx8Exe $Dx8Exe -Dx11Exe $Dx11Exe `
        -Runs $Runs -OutDir $Out -MaxParallel $MaxParallel -ExtraArgs '-ignoreReplaySyncErrors'
} finally {
    Remove-Item env:ZH_TEST_FILTER, env:ZH_TEST_FILTER_MODE -ErrorAction SilentlyContinue
    foreach ($n in $names) {
        $p = Join-Path $data $n
        if ($had[$n]) {
            Copy-Item (Join-Path $backup $n) $p -Force
            if ((Get-FileHash $p).Hash -ne $hashBefore[$n]) { Write-Warning "$n nicht gleich der Sicherung" } else { "$n zurueck (Hash gleich)" }
        } else { Remove-Item $p -ErrorAction SilentlyContinue; "$n entfernt (gab es vorher nicht)" }
    }
}
