# Bildrate und Grafikspeicher in der Gebaeude-Szene (Kamera wandert ueber alle 34 Gebaeude), Pakete im Wechsel, Fenster im Hintergrund.
param([int]$Runden=3,[int]$Von=200,[int]$Bis=5000,[string[]]$Mods=@('mod-alt','mod-neu'))
$g='D:\ZH-Engine-Test-x64-3b'; $w='D:\ZH-Messung\modelle-hd'
$opt='C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data\Options*.ini'
$h={ (Get-ChildItem $opt | % { (Get-FileHash $_).Hash }) -join '|' }; $vor=& $h
$env:ZH_BAU_SZENE='1'; $env:ZH_BAU_ZOOM='1.0'
:alles for ($n=1; $n -le $Runden; $n++) { foreach ($m in $Mods) {
  if (Get-Process generalszh* -ErrorAction SilentlyContinue) { 'Abbruch: es laeuft ein Spiel'; break alles }
  $d="$w\last\$m-$n"; New-Item -ItemType Directory -Force $d | Out-Null; $t0=Get-Date
  $p=Start-Process "$g\generalszh-bauszene.exe" -ArgumentList '-win','-background','-xres',1920,'-yres',1080,'-mute','-noFPSLimit','-setCwd','C:\Users\leonh\Desktop\game','-mod',"$w\$m",'-ignoreReplaySyncErrors','-replay','pruefluecken\superwaffen-nah.rep','-captureFrames',"$Von,$Bis",'-captureDir',$d -WorkingDirectory $g -PassThru
  $p.PriorityClass='BelowNormal'; $v=0; $ram=0
  while (-not $p.HasExited -and ((Get-Date)-$t0).TotalSeconds -lt 120) {
    try { $x=((Get-Counter "\GPU Process Memory(pid_$($p.Id)_*)\Dedicated Usage" -ErrorAction Stop).CounterSamples | Measure-Object CookedValue -Sum).Sum/1MB; if ($x -gt $v) { $v=$x } } catch { Start-Sleep -Milliseconds 300 }
    try { $p.Refresh(); if ($p.WorkingSet64/1MB -gt $ram) { $ram=$p.WorkingSet64/1MB } } catch {}
  }
  if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; "Zeitlimit $m $n"; continue }
  $f=@(Get-ChildItem $d -Filter *.bmp | Where-Object { $_.LastWriteTime -gt $t0 } | Sort-Object LastWriteTime)
  if ($f.Count -ne 2) { "$m ${n}: $($f.Count) Bilder, ungueltig"; continue }
  $s=($f[1].LastWriteTime-$f[0].LastWriteTime).TotalSeconds
  '{0} Runde {1}: {2:N1} Bilder/s, Laden {3:N1} s, Grafikspeicher {4:N0} MB, RAM {5:N0} MB' -f $m,$n,(($Bis-$Von)/$s),($f[0].LastWriteTime-$t0).TotalSeconds,$v,$ram
} }
Remove-Item Env:ZH_BAU_SZENE,Env:ZH_BAU_ZOOM
if ($vor -eq (& $h)) {'Optionen unveraendert'} else {'ACHTUNG Optionen geaendert'}
