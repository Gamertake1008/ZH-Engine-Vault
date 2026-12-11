# Aufgabe 40/41 (Kollege): 10 Pruef-Replays mit mehreren exe aufnehmen, hoechstens -MaxParallel gleichzeitig.
#   powershell -File a40-laeufe.ps1 -OutDir D:\ZH-Messung\a40 -Laeufe 'dx8=generalszh-s7b-dx8.exe','alt=generalszh-s7b-dx11.exe'
# Bilder: <OutDir>\<lauf>\<replay>\frame_NNNNNN.bmp, DX11-Protokoll je Lauf und Replay: <OutDir>\<lauf>\<replay>.d3d11.log
param([string] $OutDir, [string[]] $Laeufe, [int] $MaxParallel = 12, [string] $GameDir = 'D:\ZH-Engine-Test')
$ErrorActionPreference = 'Stop'
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laufen noch Spiele.' }
$env:ZH_TEST_NO_NV_DXT1 = '1'
$runs = 'pruefluecken\messung1.rep=300,900,1800,3600,5400,7200,9000', 'pruefluecken\messung-wasser.rep=600,1200,1800,2400,3000,3600,4200,4800',
  'pruefluecken\bitter-winter.rep=300,900,1200,1800,2100', 'pruefluecken\blitze.rep=576,1358,2136,6340,7000,8000',
  'pruefluecken\emp-patriot.rep=3600,3750,5850,6000,6750,7050,7800', 'pruefluecken\lights-out.rep=300,2100,2400,4200,5400,5700,6000',
  'pruefluecken\tournament-city.rep=2100,3300,5100,5260,5400,6900,9900,10200,11400,12600,13500',
  'pruefluecken\wellen.rep=60,80,100,120,140,160', 'pruefluecken\winding-river.rep=600,900,1500,2100,2400',
  'pruefluecken\acht-farben-2.rep=3000,6000,9000,12000,14000'
$liste = @()
foreach ($l in $Laeufe) {
  $tag, $exe = $l.Split('=')
  foreach ($r in $runs) {
    $replay, $frames = $r.Split('=')
    $name = [IO.Path]::GetFileNameWithoutExtension($replay)
    $liste += [pscustomobject]@{ Tag = $tag; Exe = $exe; Replay = $replay; Frames = $frames; Dir = (Join-Path $OutDir "$tag\$name"); Log = (Join-Path $OutDir "$tag\$name.d3d11.log") }
  }
}
# Lange Replays zuerst, damit am Ende nicht eines allein laeuft
$liste = $liste | Sort-Object { -[int](($_.Frames.Split(',') | Measure-Object -Maximum).Maximum) }
$running = @()
foreach ($c in $liste) {
  while (@($running | Where-Object { -not $_.HasExited }).Count -ge $MaxParallel) { Start-Sleep -Milliseconds 500 }
  Remove-Item -Recurse -Force $c.Dir -ErrorAction SilentlyContinue
  New-Item -ItemType Directory -Force $c.Dir | Out-Null
  $env:ZH_D3D11_LOG = $c.Log
  $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit', '-replay', $c.Replay, '-captureFrames', $c.Frames, '-captureDir', $c.Dir)
  $running += Start-Process -FilePath (Join-Path $GameDir $c.Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
}
foreach ($p in $running) { $p.WaitForExit() }
foreach ($c in $liste) {
  $soll = $c.Frames.Split(',').Count
  $ist = @(Get-ChildItem $c.Dir -Filter 'frame_*.bmp' -ErrorAction SilentlyContinue).Count
  if ($ist -ne $soll) { Write-Output "FEHLT: $($c.Tag) $($c.Replay) $ist/$soll" }
}
Write-Output 'fertig'
