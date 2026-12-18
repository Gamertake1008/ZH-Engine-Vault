# Prueft, ob Speichern das Spiel veraendert: Replay ohne Speichern gegen Replay mit Speichern bei -Frame (laeuft weiter).
param([string]$Replay='blitze',[int]$Frame=3100,[int]$N=300,[string]$Name='s1')
$ErrorActionPreference='Stop'
$s='C:\Users\tanki\AppData\Local\Temp\claude\s\755296078651\scratchpad'; $Exe="$s\spuren\savetest\generalszh.exe"
$common=@('-setCwd',"`"$s\jlroot\game`"",'-mod',"`"$s\hdfx\modd4`"",'-mute','-win','-xres',1280,'-yres',720,'-noFPSLimit','-replay',"pruefluecken\$Replay.rep",'-ignoreReplaySyncErrors','-captureFastForward','-captureFrames','999999','-captureDir',"`"$s\beitritt\cap`"")
function Start-Game([string[]]$a){ $p=Start-Process -FilePath $Exe -ArgumentList $a -WorkingDirectory (Split-Path $Exe) -PassThru
  if (-not $p.WaitForExit(50*60*1000)) { Stop-Process -Id $p.Id -Force; throw "Zeitueberschreitung" } }
$vars='ZH_TEST_SAVE_AT','ZH_TEST_SAVE_NAME','ZH_TEST_SAVE_NOQUIT','ZH_TEST_CRCDUMP','ZH_TEST_CRCDUMP_FROM','ZH_TEST_CRCDUMP_TO','ZH_TEST_CRCDUMP_DEEP'
function Clear-TestEnv { foreach ($v in $vars) { Remove-Item "Env:$v" -ErrorAction SilentlyContinue } }
$d0="$s\beitritt\$Name-ohne"; $d1="$s\beitritt\$Name-mit"
foreach ($d in $d0,$d1) { Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $d | Out-Null }
try {
  Clear-TestEnv; $env:ZH_TEST_CRCDUMP=$d0; $env:ZH_TEST_CRCDUMP_FROM="$($Frame+1)"; $env:ZH_TEST_CRCDUMP_TO="$($Frame+$N)"; Start-Game $common
  Clear-TestEnv; $env:ZH_TEST_SAVE_AT="$Frame"; $env:ZH_TEST_SAVE_NAME="$Name-x.sav"; $env:ZH_TEST_SAVE_NOQUIT='1'; $env:ZH_TEST_CRCDUMP=$d1; $env:ZH_TEST_CRCDUMP_FROM="$($Frame+1)"; $env:ZH_TEST_CRCDUMP_TO="$($Frame+$N)"; Start-Game $common
} finally { Clear-TestEnv }
$gleich=0; $erste=$null
foreach ($f in ($Frame+1)..($Frame+$N)) { $a=Get-Content "$d0\f$f.txt" -TotalCount 1 -ErrorAction SilentlyContinue; $b=Get-Content "$d1\f$f.txt" -TotalCount 1 -ErrorAction SilentlyContinue
  if ($a -and $a -eq $b) { $gleich++ } elseif (-not $erste) { $erste=$f; "$f ohne: $a | mit: $b" } }
"Speichern-Test: gleich $gleich von $N, erste Abweichung: $(if ($erste) { $erste } else { 'keine' })"
