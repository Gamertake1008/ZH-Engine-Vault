# Speichert im Replay bei -Frame, laedt den Stand und schreibt in beiden Laeufen die Pruefsummen der Bilder Frame+1..Frame+N.
param([string]$Replay='blitze',[int]$Frame=3100,[int]$N=5,[string]$Name='c1',[switch]$KeineNeueSicherung,[int]$TiefAb=0,[int]$ZellenAb=0)
$ErrorActionPreference='Stop'
$s='C:\Users\tanki\AppData\Local\Temp\claude\s\755296078651\scratchpad'; $Exe="$s\spuren\savetest\generalszh.exe"
$dataDir=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data'
$saveDir=Join-Path $dataDir 'Save'
$opt=Join-Path $dataDir 'Options.ini'; $optReplay=Join-Path $dataDir 'Options_Instance02.ini'; $optBak="$opt.weiterlauf"
if (Test-Path $optBak) { Move-Item -Force $optBak $opt }
$common=@('-setCwd',"`"$s\jlroot\game`"",'-mod',"`"$s\hdfx\modd4`"",'-mute','-win','-xres',1280,'-yres',720,'-noFPSLimit')
$rep=@('-replay',"pruefluecken\$Replay.rep",'-ignoreReplaySyncErrors','-captureFastForward','-captureFrames','999999','-captureDir',"`"$s\beitritt\cap`"")
function Start-Game([string[]]$a){ $p=Start-Process -FilePath $Exe -ArgumentList $a -WorkingDirectory (Split-Path $Exe) -PassThru
  if (-not $p.WaitForExit(50*60*1000)) { Stop-Process -Id $p.Id -Force; throw "Zeitueberschreitung" } }
function Clear-TestEnv { foreach ($v in 'ZH_TEST_SAVE_AT','ZH_TEST_SAVE_NAME','ZH_TEST_SAVE_AFTER_LOAD','ZH_TEST_CRCDUMP','ZH_TEST_CRCDUMP_FROM','ZH_TEST_CRCDUMP_TO','ZH_TEST_QLOG','ZH_TEST_SMLOG','ZH_TEST_SMLOG_IDS','ZH_TEST_CRCDUMP_DEEP','ZH_TEST_THLOG','ZH_TEST_THLOG_ID','ZH_TEST_GRLOG','ZH_TEST_ZLOG','ZH_TEST_CELLDUMP','ZH_TEST_CELLDUMP_FROM','ZH_TEST_CELLDUMP_TO') { Remove-Item "Env:$v" -ErrorAction SilentlyContinue } }
$sav="$Name-a.sav"; $dr="$s\beitritt\$Name-replay"; $dl="$s\beitritt\$Name-geladen"
foreach ($d in $dr,$dl) { Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $d | Out-Null }
try {
  if (-not $KeineNeueSicherung) { Remove-Item (Join-Path $saveDir $sav) -ErrorAction SilentlyContinue; Clear-TestEnv; $env:ZH_TEST_SAVE_AT="$Frame"; $env:ZH_TEST_SAVE_NAME=$sav; Start-Game ($common+$rep) }
  Clear-TestEnv; $env:ZH_TEST_QLOG="$dr\q.txt"; $env:ZH_TEST_THLOG="$dr\th.txt"; $env:ZH_TEST_GRLOG="$dr\gr.txt"; $env:ZH_TEST_ZLOG="$dr\z.txt"; if ($ZellenAb) { $env:ZH_TEST_CELLDUMP=$dr; $env:ZH_TEST_CELLDUMP_FROM="$ZellenAb"; $env:ZH_TEST_CELLDUMP_TO="$($Frame+$N)" }; $env:ZH_TEST_THLOG_ID='422'; $env:ZH_TEST_SMLOG="$dr\sm.txt"; $env:ZH_TEST_SMLOG_IDS='396,400'; if ($TiefAb) { $env:ZH_TEST_CRCDUMP_DEEP="$TiefAb" } elseif ($N -le 10) { $env:ZH_TEST_CRCDUMP_DEEP='1' }; $env:ZH_TEST_CRCDUMP=$dr; $env:ZH_TEST_CRCDUMP_FROM="$($Frame+1)"; $env:ZH_TEST_CRCDUMP_TO="$($Frame+$N)"; Start-Game ($common+$rep)
  Clear-TestEnv
  if (Test-Path $optReplay) { Copy-Item $opt $optBak; Copy-Item -Force $optReplay $opt }
  $env:ZH_TEST_QLOG="$dl\q.txt"; $env:ZH_TEST_THLOG="$dl\th.txt"; $env:ZH_TEST_GRLOG="$dl\gr.txt"; $env:ZH_TEST_ZLOG="$dl\z.txt"; if ($ZellenAb) { $env:ZH_TEST_CELLDUMP=$dl; $env:ZH_TEST_CELLDUMP_FROM="$ZellenAb"; $env:ZH_TEST_CELLDUMP_TO="$($Frame+$N)" }; $env:ZH_TEST_THLOG_ID='422'; $env:ZH_TEST_SMLOG="$dl\sm.txt"; $env:ZH_TEST_SMLOG_IDS='396,400'; if ($TiefAb) { $env:ZH_TEST_CRCDUMP_DEEP="$TiefAb" } elseif ($N -le 10) { $env:ZH_TEST_CRCDUMP_DEEP='1' }; $env:ZH_TEST_CRCDUMP=$dl; $env:ZH_TEST_CRCDUMP_FROM="$($Frame+1)"; $env:ZH_TEST_CRCDUMP_TO="$($Frame+$N)"; Start-Game ($common+@('-loadsave',"`"$(Join-Path $saveDir $sav)`""))
} finally { Clear-TestEnv; if (Test-Path $optBak) { Move-Item -Force $optBak $opt } }
$gleich=0; $erste=$null; $fehlt=0
foreach ($f in ($Frame+1)..($Frame+$N)) { $a=Get-Content "$dr\f$f.txt" -TotalCount 1 -ErrorAction SilentlyContinue; $b=Get-Content "$dl\f$f.txt" -TotalCount 1 -ErrorAction SilentlyContinue
  if (-not $a -or -not $b) { $fehlt++ } elseif ($a -eq $b) { $gleich++ } elseif (-not $erste) { $erste=$f }
  if ($N -le 10 -or ($erste -eq $f)) { "$f replay: $a | geladen: $b" } }
"Gleich $gleich von $N, fehlend $fehlt, erste Abweichung: $(if ($erste) { $erste } else { 'keine' })"
