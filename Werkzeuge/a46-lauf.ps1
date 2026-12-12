# a46-lauf.ps1 (Kollege, Kantenrest MSAA): Laeufe mit Kantenglaettung und je Lauf eigener Umgebung.
# Jobs: 'name|exe|drawmax|replay|frames' (drawmax -1 = alles zeichnen). Je Lauf Bilder in <Out>\<name>,
# Zeichenzahl je Bild in <Out>\<name>.draws (Test-Patch drawmax-test.py).
# Schreibt AntiAliasing in Options_Instance02 bis 01+MaxParallel, sichert vorher und prueft danach per Hash.
param(
    [string[]] $Jobs,
    [string] $Out,
    [int] $Samples = 8,
    [int] $MaxParallel = 8,
    [string] $GameDir = 'D:\ZH-Engine-Test',
    [int] $TimeoutMinutes = 15
)
$ErrorActionPreference = 'Stop'
$data = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data'
$backup = Join-Path $Out 'options-sicherung'
New-Item -ItemType Directory -Force $backup | Out-Null
$names = 2..(1 + $MaxParallel) | ForEach-Object { 'Options_Instance{0:D2}.ini' -f $_ }
$had = @{}; $hashBefore = @{}
foreach ($n in $names) {
    $p = Join-Path $data $n; $had[$n] = Test-Path $p
    if ($had[$n]) { Copy-Item $p (Join-Path $backup $n) -Force; $hashBefore[$n] = (Get-FileHash $p).Hash }
}
$running = @()
try {
    foreach ($n in $names) {
        $lines = if ($had[$n]) { @(Get-Content (Join-Path $backup $n) | Where-Object { $_ -notmatch '^AntiAliasing' }) } else { @() }
        $lines += "AntiAliasing = $Samples"
        Set-Content -Path (Join-Path $data $n) -Value $lines -Encoding ascii
    }
    $env:ZH_TEST_NO_NV_DXT1 = '1'
    foreach ($j in $Jobs) {
        $name, $exe, $max, $replay, $frames = $j.Split('|')
        while (@($running | Where-Object { -not $_.P.HasExited }).Count -ge $MaxParallel) {
            foreach ($r in $running) { if (-not $r.P.HasExited -and ((Get-Date) - $r.Started).TotalMinutes -ge $TimeoutMinutes) { Stop-Process -Id $r.P.Id -Force; Write-Host "$($r.Name): Zeitlimit" } }
            Start-Sleep -Milliseconds 500
        }
        $dir = Join-Path $Out $name
        New-Item -ItemType Directory -Force $dir | Out-Null
        $env:ZH_TEST_DRAWMAX = $max
        $env:ZH_TEST_DRAWLOG = Join-Path $Out "$name.draws"; if ($env:A46_SEQ) { $env:ZH_TEST_DRAWSEQ = $env:A46_SEQ }; $env:ZH_TEST_DRAWSKIP = $(if ($exe -match "dx11") { $env:A46_SKIP11 } else { $env:A46_SKIP8 })
        $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit', '-replay', $replay, '-captureFrames', $frames,
               '-captureDir', $dir, '-ignoreReplaySyncErrors')
        $p = Start-Process -FilePath (Join-Path $GameDir $exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
        $running += [pscustomobject]@{ P = $p; Name = $name; Started = Get-Date }
    }
    while (@($running | Where-Object { -not $_.P.HasExited }).Count -gt 0) {
        foreach ($r in $running) { if (-not $r.P.HasExited -and ((Get-Date) - $r.Started).TotalMinutes -ge $TimeoutMinutes) { Stop-Process -Id $r.P.Id -Force; Write-Host "$($r.Name): Zeitlimit" } }
        Start-Sleep -Milliseconds 500
    }
    foreach ($r in $running) { $r.P.WaitForExit(); "$($r.Name) exit $($r.P.ExitCode)" }
} finally {
    foreach ($r in $running) { if (-not $r.P.HasExited) { Stop-Process -Id $r.P.Id -Force } }
    Remove-Item env:ZH_TEST_DRAWMAX, env:ZH_TEST_DRAWLOG, env:ZH_TEST_NO_NV_DXT1 -ErrorAction SilentlyContinue
    foreach ($n in $names) {
        $p = Join-Path $data $n
        if ($had[$n]) {
            Copy-Item (Join-Path $backup $n) $p -Force
            if ((Get-FileHash $p).Hash -ne $hashBefore[$n]) { Write-Warning "$n nicht gleich der Sicherung" }
        } else { Remove-Item $p -ErrorAction SilentlyContinue }
    }
}
