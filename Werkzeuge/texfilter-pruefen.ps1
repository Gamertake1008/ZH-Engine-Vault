# Prueft die Texturfilter-Einstellungen (Replays/Liste.md, Kollege): je Einstellung messung1 und
# tournament-city an den Pruefbildern, Basis gegen Umbau streng.
# Laufen mehrere Spiele gleichzeitig, bekommt jedes eine eigene Instanznummer (ClientInstance.cpp,
# ein Replay-Lauf beginnt bei 2) und liest Options_InstanceNN.ini (OptionPreferences.cpp). Darum
# kommt die Einstellung in die Dateien 02..13; vorhandene werden gesichert und byte-gleich
# zurueckgestellt, neu angelegte am Ende geloescht.
param(
    [string] $PortExe = 'generalszh-port-texfilter.exe',
    [string] $OutRoot = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\texfilter-check')
)
$ErrorActionPreference = 'Stop'
$dataDir = Join-Path $env:USERPROFILE 'Documents\Command and Conquer Generals Zero Hour Data'
$saved = @{}
foreach ($n in 2..13) {
    $f = Join-Path $dataDir ('Options_Instance{0:D2}.ini' -f $n)
    if (Test-Path $f) {
        $saved[$f] = [IO.File]::ReadAllBytes($f)
        Copy-Item $f (Join-Path $env:LOCALAPPDATA ('ZH-Engine\' + (Split-Path $f -Leaf) + '.vor-texfilter')) -Force
    } else { $saved[$f] = $null }
}
$hashes = @{}
foreach ($f in @($saved.Keys)) { if ($saved[$f]) { $hashes[$f] = (Get-FileHash $f).Hash } }
$cases = [ordered]@{
    'None'      = "TextureFilter = None`r`n"
    'Point'     = "TextureFilter = Point`r`n"
    'Trilinear' = "TextureFilter = Trilinear`r`n"
    'Aniso2'    = "TextureFilter = Anisotropic`r`nAnisotropyLevel = 2`r`n"
    'Aniso4'    = "TextureFilter = Anisotropic`r`nAnisotropyLevel = 4`r`n"
    'Aniso8'    = "TextureFilter = Anisotropic`r`nAnisotropyLevel = 8`r`n"
    'Aniso16'   = "TextureFilter = Anisotropic`r`nAnisotropyLevel = 16`r`n"
}
try {
    foreach ($name in $cases.Keys) {
        foreach ($f in @($saved.Keys)) {
            $orig = if ($saved[$f]) { [Text.Encoding]::ASCII.GetString($saved[$f]) } else { '' }
            [IO.File]::WriteAllBytes($f, [Text.Encoding]::ASCII.GetBytes($orig + $cases[$name]))
        }
        Write-Output "===== $name ====="
        & C:\Users\tanki\Desktop\ZH-Engine\scripts\renderer\multi-check.ps1 -MaxParallel 12 -PortExe $PortExe `
            -OutDir (Join-Path $OutRoot $name) `
            -Runs 'messung1.rep=300,900,1800,3600','pruefluecken\tournament-city.rep=1250,2050,4300,4360,4390'
    }
}
finally {
    foreach ($f in @($saved.Keys)) {
        if ($saved[$f]) {
            [IO.File]::WriteAllBytes($f, $saved[$f])
            if ((Get-FileHash $f).Hash -ne $hashes[$f]) { Write-Output "FEHLER: $f nicht zurueckgestellt!" }
        } elseif (Test-Path $f) { Remove-Item $f }
    }
    Write-Output 'Options-Dateien zurueckgestellt (Hashes geprueft, neue geloescht).'
}
