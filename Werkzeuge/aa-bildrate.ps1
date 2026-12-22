# Bildrate der Kantenglaettung: Zeit zwischen zwei Aufnahmen eines Replays (ohne Ladezeit), Stufen im Wechsel.
param([int]$Runden = 3, [int]$Von = 1200, [int]$Bis = 9000)
$g = 'D:\ZH-Engine-Test-x64-3b'; $r = 'D:\ZH-Messung\aa-pruef\fps'
$opt = 'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data'
function Get-OptHash { (Get-ChildItem $opt -Filter 'Options*.ini' | ForEach-Object { "$($_.Name) $((Get-FileHash $_.FullName).Hash)" }) -join '|' }
$vorher = Get-OptHash
:alles for ($n = 1; $n -le $Runden; $n++) {
  foreach ($stufe in 0, 4, 8) {
    if (Get-Process generalszh* -ErrorAction SilentlyContinue) { 'Abbruch: anderes Spiel laeuft'; break alles }
    $d = Join-Path $r "stufe$stufe-runde$n"
    New-Item -ItemType Directory -Force $d | Out-Null
    Get-ChildItem $d -File | Remove-Item
    $a = @('-win','-xres',1920,'-yres',1080,'-mute','-noFPSLimit','-setCwd','C:\Users\leonh\Desktop\game','-ignoreReplaySyncErrors','-replay','pruefluecken\emp-patriot.rep','-captureFrames',"$Von,$Bis",'-captureDir',$d,'-antiAliasing',$stufe)
    $p = Start-Process -FilePath "$g\generalszh-aa.exe" -ArgumentList $a -WorkingDirectory $g -PassThru
    $gpu = @(); $fremd = $false; $ende = (Get-Date).AddMinutes(8)
    while (-not $p.HasExited -and (Get-Date) -lt $ende) {
      $gpu += [int](nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits)
      if (Get-Process generalszh* -ErrorAction SilentlyContinue | Where-Object { $_.Id -ne $p.Id }) { $fremd = $true }
      Start-Sleep -Milliseconds 1000
    }
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; "Zeitlimit stufe $stufe runde $n"; continue }
    $f = @(Get-ChildItem $d -Filter *.bmp | Sort-Object LastWriteTime)
    if ($f.Count -ne 2) { "stufe $stufe runde ${n}: $($f.Count) Bilder statt 2, ungueltig"; continue }
    $s = ($f[1].LastWriteTime - $f[0].LastWriteTime).TotalSeconds
    $m = ($gpu | Sort-Object)[[int]($gpu.Count / 2)]
    "stufe {0} runde {1}: {2:N2} s, {3:N1} Bilder/s, GPU Mittelwert(Median) {4} %, max {5} %{6}" -f $stufe, $n, $s, (($Bis - $Von) / $s), $m, ($gpu | Measure-Object -Maximum).Maximum, $(if ($fremd) { ', FREMDES SPIEL LIEF' })
  }
}
if ($vorher -eq (Get-OptHash)) { 'Optionsdateien unveraendert' } else { 'ACHTUNG Optionsdateien geaendert' }
