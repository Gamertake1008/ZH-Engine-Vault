# Startet eine Zaehl-exe (Test-Einbau, schreibt beim Beenden nach ZH_TEST_COUNT_FILE) fuer
# alle Pruef-Replays gleichzeitig und zeigt die Zaehlungen.
param([string] $Exe = 'generalszh-zaehl-dx8renderer.exe',
      [string] $OutDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\zaehl-dx8renderer'))
$game = 'C:\Users\tanki\ZH-Engine-Test'
New-Item -ItemType Directory -Force $OutDir | Out-Null
$runs = [ordered]@{ 'messung1'='messung1.rep|9000'; 'messung-wasser'='messung-wasser.rep|4800';
  'bitter-winter'='pruefluecken\bitter-winter.rep|2100'; 'blitze'='pruefluecken\blitze.rep|8000';
  'emp-patriot'='pruefluecken\emp-patriot.rep|7800'; 'lights-out'='pruefluecken\lights-out.rep|6000';
  'tournament-city'='pruefluecken\tournament-city.rep|13500'; 'wellen'='pruefluecken\wellen.rep|160';
  'winding-river'='pruefluecken\winding-river.rep|2400' }
$procs = @()
foreach ($k in $runs.Keys) {
    $rep, $last = $runs[$k].Split('|')
    $env:ZH_TEST_COUNT_FILE = Join-Path $OutDir "$k.txt"
    $a = @('-win','-xres',1280,'-yres',720,'-noaudio','-nomusic','-noFPSLimit','-replay',$rep,
           '-captureFrames',$last,'-captureDir',(Join-Path $OutDir "shots-$k"))
    $procs += Start-Process -FilePath (Join-Path $game $Exe) -ArgumentList $a -WorkingDirectory $game -PassThru
}
$env:ZH_TEST_COUNT_FILE = $null
foreach ($p in $procs) { if (-not $p.WaitForExit(900000)) { $p.Kill() } }
foreach ($k in $runs.Keys) {
    $f = Join-Path $OutDir "$k.txt"
    $t = if (Test-Path $f) { (Get-Content $f) -join ', ' } else { 'keine Datei' }
    Write-Output "${k}: $t"
}
