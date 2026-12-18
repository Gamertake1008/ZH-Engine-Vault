# Weiterlauf-Test wie Contra-Engine-Dev/Werkzeuge/spielstand/weiterlauf.ps1, fuer die x64-Test-exe mit -setCwd.
param([string]$Replay='blitze',[int]$Frame=3100,[int]$Later=3101,[string]$Prefix='wl',[string]$Exe='C:\Users\tanki\AppData\Local\Temp\claude\s\755296078651\scratchpad\spuren\savetest\generalszh.exe',[string]$Extra='')
$ErrorActionPreference='Stop'
$s='C:\Users\tanki\AppData\Local\Temp\claude\s\755296078651\scratchpad'
$dataDir=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Command and Conquer Generals Zero Hour Data'
$saveDir=Join-Path $dataDir 'Save'; New-Item -ItemType Directory -Force $saveDir | Out-Null
$opt=Join-Path $dataDir 'Options.ini'; $optReplay=Join-Path $dataDir 'Options_Instance02.ini'; $optBak="$opt.weiterlauf"
if (Test-Path $optBak) { Move-Item -Force $optBak $opt }
$common=@('-setCwd',"`"$s\jlroot\game`"",'-mod',"`"$s\hdfx\modd4`"",'-mute','-win','-xres',1280,'-yres',720,'-noFPSLimit')
if ($Extra) { $common += ($Extra -split ' ') }
function Start-Game([string[]]$a){ $p=Start-Process -FilePath $Exe -ArgumentList $a -WorkingDirectory (Split-Path $Exe) -PassThru
  if (-not $p.WaitForExit(50*60*1000)) { Stop-Process -Id $p.Id -Force; throw "Zeitueberschreitung" } }
function Clear-TestEnv { foreach ($v in 'ZH_TEST_SAVE_AT','ZH_TEST_SAVE_NAME','ZH_TEST_SAVE_AFTER_LOAD') { Remove-Item "Env:$v" -ErrorAction SilentlyContinue } }
$names=@('a','r','w') | ForEach-Object { "$Prefix-$_.sav" }
$names | ForEach-Object { Remove-Item (Join-Path $saveDir $_) -ErrorAction SilentlyContinue }
try {
  foreach ($x in @(@($Frame,$names[0]),@($Later,$names[1]))) { Clear-TestEnv; $env:ZH_TEST_SAVE_AT="$($x[0])"; $env:ZH_TEST_SAVE_NAME=$x[1]; Start-Game ($common+@('-replay',"pruefluecken\$Replay.rep",'-ignoreReplaySyncErrors','-captureFastForward','-captureFrames','999999','-captureDir',"`"$s\beitritt\cap`"")) }
  Clear-TestEnv
  if (Test-Path $optReplay) { Copy-Item $opt $optBak; Copy-Item -Force $optReplay $opt }
  $src=Join-Path $saveDir $names[0]; if (-not (Test-Path $src)) { throw "fehlt: $src" }
  $env:ZH_TEST_SAVE_AT="$Later"; $env:ZH_TEST_SAVE_NAME=$names[2]; Start-Game ($common+@('-loadsave',"`"$src`""))
} finally { Clear-TestEnv; if (Test-Path $optBak) { Move-Item -Force $optBak $opt } }
"== {0} gegen {1}" -f $names[1],$names[2]
& py -3.14 'C:\Users\tanki\Desktop\Contra-Engine-Dev\Werkzeuge\spielstand\savediff.py' (Join-Path $saveDir $names[1]) (Join-Path $saveDir $names[2])
