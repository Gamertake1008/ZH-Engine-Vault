# 6g9: flaches Gelaende ueber flat-test.py erzwingen, Varianten (Wolken, Lichtkarte, Shroud) x exe.
#   powershell -File 6g9-flat.ps1 -Out D:\ZH-Messung\6g9\lauf -Exes generalszh-x-dx8.exe,generalszh-x-dx11.exe [-Replay messung1] [-Frames 300,900] [-Varianten A,B,...]
param([string] $Out, [string[]] $Exes, [string] $Replay = 'messung1', [string] $Frames = '300,900', [string[]] $Varianten = @(), [int] $MaxParallel = 12)
$g = 'D:\ZH-Engine-Test'
$Exes = @($Exes | ForEach-Object { $_ -split ',' } | Where-Object { $_ }); $Varianten = @($Varianten | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$alle = [ordered]@{ 'A-normal'=@{}; 'B-flat-wl'=@{FLAT='1';CLOUD='1';LIGHT='1'}; 'C-flat'=@{FLAT='1';CLOUD='0';LIGHT='0'};
  'D-flat-w'=@{FLAT='1';CLOUD='1';LIGHT='0'}; 'E-flat-l'=@{FLAT='1';CLOUD='0';LIGHT='1'}; 'F-flat-ohne'=@{FLAT='1';CLOUD='0';LIGHT='0';NOSHROUD='1'};
  'G-flat-ohne-wl'=@{FLAT='1';CLOUD='1';LIGHT='1';NOSHROUD='1'}; 'H-flat-ohne-w'=@{FLAT='1';CLOUD='1';LIGHT='0';NOSHROUD='1'} }
if ($Varianten.Count -eq 0) { $Varianten = @($alle.Keys) }
$env:ZH_TEST_NO_EFFECTS = '1'; $env:ZH_TEST_NO_NV_DXT1 = '1'
$jobs = foreach ($exe in $Exes) { foreach ($k in $Varianten) { [pscustomobject]@{ Exe = $exe; Var = $k } } }
$running = @()
foreach ($j in $jobs) {
  while (($running | Where-Object { -not $_.HasExited }).Count -ge $MaxParallel) { Start-Sleep 2 }
  $d = Join-Path $Out (Join-Path ([IO.Path]::GetFileNameWithoutExtension($j.Exe)) $j.Var)
  Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $d | Out-Null
  foreach ($n in 'FLAT','CLOUD','LIGHT','NOSHROUD') { $name = if ($n -eq 'FLAT') {'ZH_TEST_FLAT'} else {"ZH_TEST_FLAT_$n"}
    if ($alle[$j.Var].Contains($n)) { Set-Item "Env:$name" $alle[$j.Var][$n] } else { Remove-Item "Env:$name" -ErrorAction SilentlyContinue } }
  $env:ZH_TEST_FLAT_LOG = "$d\flat.txt"; $env:ZH_D3D11_LOG = "$d\d3d11.log"
  $running += Start-Process -FilePath "$g\$($j.Exe)" -ArgumentList '-mute','-win','-xres',1280,'-yres',720,'-replay',"pruefluecken\$Replay.rep",'-captureFrames',$Frames,'-captureDir',$d -WorkingDirectory $g -PassThru
  Start-Sleep 3
}
$running | Wait-Process -Timeout 3600
foreach ($n in 'ZH_TEST_FLAT','ZH_TEST_FLAT_CLOUD','ZH_TEST_FLAT_LIGHT','ZH_TEST_FLAT_NOSHROUD','ZH_TEST_FLAT_LOG','ZH_D3D11_LOG') { Remove-Item "Env:$n" -ErrorAction SilentlyContinue }
foreach ($j in $jobs) { $d = Join-Path $Out (Join-Path ([IO.Path]::GetFileNameWithoutExtension($j.Exe)) $j.Var)
  $l = if (Test-Path "$d\flat.txt") { (Get-Content "$d\flat.txt" | Select-Object -Last 1) } else { 'kein Flat-Aufruf' }
  "{0} {1}: {2} Bilder; {3}" -f $j.Exe, $j.Var, (Get-ChildItem $d -Filter 'frame_*.bmp').Count, $l }
